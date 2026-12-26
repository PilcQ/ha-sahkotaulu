"""Prices without Home Assistant running."""

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from custom_components.sahkotaulu.price import Prices, Transfer, parse_reader, parse_state, unit_factor
from custom_components.sahkotaulu.sources import SourceError


def test_reader_prices_are_minor_units():
    p = parse_reader({"price": None, "currency": "EUR", "prices": [[7200000, 9], [3600000, 8.1], ["x", 1], [1, None], 5]})
    assert p.current is None and p.slots == ((3600, pytest.approx(0.081)), (7200, 0.09))


@pytest.mark.parametrize("bad", [None, [], {}, {"currency": 1}])
def test_bad_reader_prices(bad):
    with pytest.raises(SourceError):
        parse_reader(bad)


def test_price_at():
    p = Prices("EUR", 0.5, ((0, 0.1), (900, 0.2), (1800, 0.3)))
    assert [p.at(t) for t in (-1, 0, 899, 900, 1800, 2699, 2700)] == [None, 0.1, 0.1, 0.2, 0.3, 0.3, None]
    assert Prices("EUR", 0.5).at(1) == 0.5


@pytest.mark.parametrize(
    ("unit", "expected"),
    [
        ("c/kWh", ("EUR", 0.01)),
        ("snt/kWh", ("EUR", 0.01)),
        ("EUR/kWh", ("EUR", 1)),
        ("€/MWh", ("EUR", 0.001)),
        ("öre/kWh", ("SEK", 0.01)),
        ("W", None),
        (None, None),
        ("kWh", None),
        ("%/kWh", None),
    ],
)
def test_units(unit, expected):
    assert unit_factor(unit) == (expected if expected is None else (expected[0], pytest.approx(expected[1])))


def test_nord_pool_style_slots():
    rows = [{"start": "2026-12-24T00:00:00+02:00", "end": "x", "value": 0.05}, {"start": None, "value": 1}]
    p = parse_state("0.05", {"unit_of_measurement": "EUR/kWh", "raw_today": rows, "raw_tomorrow": None})
    assert p.slots == ((1798063200, 0.05),)


def test_reader_choice_of_a_fixed_price():
    message = {"price": 14, "currency": "EUR", "prices": [[0, 2.4], [900000, 2.6]]}
    assert parse_reader(message, spot=False).at(100) == 0.14
    assert parse_reader(message, spot=True).at(100) == 0.024


@pytest.mark.parametrize(
    ("moment", "night", "season"),
    [
        ("2026-12-28 06:59", 1, 1),  # Monday
        ("2026-12-28 07:00", 2, 2),
        ("2026-12-28 22:00", 1, 1),
        ("2026-12-26 12:00", 2, 2),  # Saturday
        ("2026-12-27 12:00", 2, 1),  # Sunday
        ("2026-07-01 12:00", 2, 1),  # summer
        ("2026-04-01 12:00", 2, 1),
        ("2026-03-31 12:00", 2, 2),
    ],
)
async def test_transfer_hours(hass, moment, night, season):
    await hass.config.async_set_time_zone("Europe/Helsinki")
    when = datetime.fromisoformat(moment).replace(tzinfo=ZoneInfo("Europe/Helsinki")).timestamp()
    assert Transfer("night", 2, 1).at(when) == night and Transfer("season", 2, 1).at(when) == season
    assert Transfer("general", 2).at(when) == 2
