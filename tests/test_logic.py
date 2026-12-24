"""The parts that need no Home Assistant."""

import pytest

from custom_components.sahkotaulu.hour import HourTracker
from custom_components.sahkotaulu.models import Reading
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


def test_free_current_ignores_production():
    r = Reading(phase_power=(-900, 100, None), current=(4, 0.5, None))
    assert r.free_current(25) == (25, 24.5, None)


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
