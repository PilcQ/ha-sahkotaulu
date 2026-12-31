"""The parts that need no Home Assistant."""

import json
import re
from pathlib import Path

import pytest

from custom_components.sahkotaulu import appliances
from custom_components.sahkotaulu.appliances import ICONS, icon_of
from custom_components.sahkotaulu.guard import NeutralWatch, OverloadWatch
from custom_components.sahkotaulu.hour import HourTracker
from custom_components.sahkotaulu.learn import Load
from custom_components.sahkotaulu.models import Reading, production_current
from custom_components.sahkotaulu.sources import SourceError
from custom_components.sahkotaulu.sources.cozify import EventParser, parse_history, parse_meter

from .conftest import METER

H = 1798149600  # a full hour


def test_meter_message():
    r = parse_meter(METER)
    assert r.power == 9800 and r.phase_power == (2240, 3830, 3730)
    assert r.current == (9.7, 16.7, 16.2) and r.energy_import == 12345.678


def test_selling_is_negative():
    r = parse_meter(METER | {"pi": [0, 0, 100, 0], "pe": [1500, 900, 0, 700]})
    assert r.power == -1500 and r.power_export == 1500 and r.power_import == 0
    assert r.phase_power == (-900, 100, -700)


@pytest.mark.parametrize("bad", [None, [], {}, {"pi": []}, {"pi": None}, "text"])
def test_bad_meter_message(bad):
    with pytest.raises(SourceError):
        parse_meter(bad)


def test_missing_phases_stay_unknown():
    r = parse_meter({"pi": [500], "u": [230, 230], "i": None})
    assert r.power == 500 and r.current == (None, None, None) and r.voltage == (None, None, None)


def test_free_current_allows_for_production_stopping():
    # L1: the home takes 20 A and the panels make 22 A, so 2 A is sold
    r = Reading(phase_power=(-460, 1150, 1150), current=(2, 5, 5))
    assert r.free_current(25, (22, 0, 0)) == ((5, 20, 20), "without_production")
    # L1: 24 A of load, 20 A from the panels
    r = Reading(phase_power=(920, 1150, 1150), current=(4, 5, 5))
    assert r.free_current(25, (20, 0, 0))[0] == (1, 20, 20)
    assert r.free_current(25, (30, 0, 0))[0][0] == -9
    assert r.free_current(25) == ((21, 20, 20), "grid")


def test_free_current_admits_hidden_load():
    r = Reading(phase_power=(-900, 100, None), current=(4, 0.5, None))
    assert r.free_current(25, None) == ((25, 24.5, None), "production_hidden")
    assert r.free_current(25, (1, 1, 1))[1] == "production_hidden"  # sells more than is made


def test_production_current():
    three = Reading(power=6900, phase_power=(2300, 2300, 2300))
    assert production_current([three]) == pytest.approx((10, 10, 10))
    one = Reading(power=2300, phase_power=(None, 2300, None))
    assert production_current([three, one]) == pytest.approx((10, 20, 10))
    assert production_current([Reading(power=-2300, current=(10, None, None))]) == (10, 0, 0)
    assert production_current([Reading(power=3)]) == (0, 0, 0)  # night
    assert production_current([Reading(power=4000)]) is None  # phases not known
    assert production_current([Reading(power=6900, phase_power=(2300, None, None))]) is None
    assert production_current([three, None]) is None


def test_overload_must_last():
    w = OverloadWatch()
    assert w.add(0, (30, 1, 1), 25) is False and w.add(50, (30, 1, 1), 25) is False
    assert w.add(55, (20, 1, 1), 25) is False and w.add(100, (30, 1, 1), 25) is False
    assert w.add(160, (30, None, 1), 25) is True
    assert w.add(170, (3, None, 1), 25) is None
    w.add(200, (30, 1, 1), 25)
    assert w.add(400, (30, 1, 1), 25) is False  # nothing is known about the break


def test_neutral_fault_needs_two_readings():
    bad, good = (262, 198, 231), (230, 231, 229)
    w = NeutralWatch()
    assert w.add(0, 1, bad) is False
    assert w.add(30, 1, bad) is False  # the same reading fetched again
    assert w.add(31, 2, bad) is True
    assert w.add(40, 3, good) is True  # the voltages of a loose neutral swing
    assert w.add(95, 4, good) is False
    w = NeutralWatch()
    w.add(0, 1, bad)
    w.add(10, 2, good)
    assert w.add(20, 3, bad) is False
    assert w.add(30, 4, (256, 254, 255)) is False and w.add(40, 5, (None, 230, 230)) is None


def test_history_is_kilowatts_and_skips_unsure():
    data = {"t": [1, 2, 3, 4, 5], "i": [1.5, None, 2, 3, 4], "f": [0, 0, 4, 1, 8]}
    assert parse_history(data) == [(1, 1500), (4, 3000)]
    assert parse_history({"t": 1}) == [] and parse_history(None) == []


def test_event_parser():
    p = EventParser()
    lines = [": hello\n", "\n", "event: A\r\n", 'data: {"a":\n', "data: 1}\n", "\n"]
    assert [e for e in map(p.feed, lines) if e] == [("A", '{"a":\n1}')]


def test_hour_forecast():
    t = HourTracker()
    for s in range(0, 1801, 10):
        t.add(H + s, 2000)
    t.add(H + 1810, 6000)
    assert t.average() == pytest.approx(2000)
    assert t.forecast(H + 1810) == pytest.approx((2000 * 1810 + 6000 * 1790) / 3600)


def test_whole_hour_is_finished_and_part_is_not():
    t = HourTracker()
    for s in range(-600, 3661, 10):
        t.add(H + s, 3000)
    assert t.pop_finished() == [(H, pytest.approx(3000))]
    assert t.pop_finished() == []


def test_long_gap_is_not_filled():
    t = HourTracker()
    t.add(H, 3000)
    t.add(H + 1800, 3000)
    assert t.measured == 90


def test_seed_uses_only_this_hour():
    t = HourTracker()
    t.seed([(H - 10, 9999), (H, 1000), (H + 10, 2000), (H + 20, 5000)], 10, H + 25)
    assert t.measured == 20 and t.average() == 1500


@pytest.mark.parametrize("name", ["Tiskikone", "Astianpesukone", "Dishwasher"])
def test_dishwasher_gets_its_icon_by_any_of_its_names(name):
    assert icon_of(Load((0.0, 0.0, 0.0), name=name)) == "mdi:dishwasher"


@pytest.mark.parametrize(
    ("name", "icon"),
    [
        ("Pizzauuni", "pizza"),
        ("Uuni", "stove"),
        ("Pihavalot", "post-lamp"),
        ("Valot", "lightbulb-group"),
        ("Kuivauskaappi", "hanger"),
        ("Kuivausrumpu", "tumble-dryer"),
        ("Grain dryer", "barley"),
        ("Robottiruohonleikkuri", "robot-mower"),
        ("Robotti-imuri", "robot-vacuum"),
        ("Autotallin pakastin", "snowflake"),
        ("Jääkaappipakastin", "fridge"),
        ("Whirlpool dishwasher", "dishwasher"),
        ("Ilmavesilämpöpumppu", "heat-pump"),
        ("Vesipumppu", "water-pump"),
        ("Auton lataus", "car-electric"),
        ("Kotiakku", "home-battery"),
        ("Kiuas", "radiator"),
        ("Sähköpatteri", "radiator-disabled"),
        ("Maatila", "cow"),
    ],
)
def test_icon_fits_the_name(name, icon):
    assert icon_of(Load((0.0, 0.0, 0.0), name=name)) == f"mdi:{icon}"


def pictures():
    """Return the icons that the card offers, with their names."""
    source = (Path(appliances.__file__).parent / "frontend" / "sahkotaulu-cards.js").read_text(encoding="utf-8")
    line = re.search(r"const PICTURES = (\[.*\]);", source)
    return json.loads(line[1])


def test_card_offers_every_automatic_icon_once():
    icons = [f"mdi:{icon}" for icon, _, _ in pictures()]
    assert len(icons) == len(set(icons))
    assert set(ICONS) <= set(icons)


def test_offered_names_bring_the_same_icon():
    for icon, *names in pictures():
        for name in names:
            assert icon_of(Load((0.0, 0.0, 0.0), name=name)) in (None, f"mdi:{icon}"), name
