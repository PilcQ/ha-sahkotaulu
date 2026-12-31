"""Tests for the sums of the receipt card."""

from datetime import timedelta

import pytest
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util

from custom_components.sahkotaulu.receipt import summarize

NOW = dt_util.parse_datetime("2026-12-27T18:30:00+00:00")
DAY = timedelta(days=1)


def rows(start, count, hours=1.0, **values):
    """Return statistics rows one after another."""
    step = hours * 3600
    return [
        {"start": start.timestamp() + n * step, "end": start.timestamp() + (n + 1) * step, **values} for n in range(count)
    ]


class Store:
    """Statistics in memory. Remembers how much was asked at a time."""

    def __init__(self, hourly, short=None):
        """Keep the rows."""
        self.hourly, self.short, self.asked = hourly, short or {}, []

    def __call__(self, start, end, ids, period):
        """Return the rows that start in the time."""
        self.asked.append((start, end, period))
        source = self.short if period == "5minute" else self.hourly
        return {
            key: found
            for key in ids
            if (found := [row for row in source.get(key, []) if start.timestamp() <= row["start"] < end.timestamp()])
        }


def days(start, count):
    """Return the edges of days."""
    return [start + n * DAY for n in range(count + 1)]


def test_steps_and_appliances_with_changing_price():
    """Each hour has its own price, and each day its own step."""
    start = NOW.replace(day=1, hour=0, minute=0)
    store = Store(
        {
            "main": rows(start, 48, change=2.0),
            "sauna": rows(start + timedelta(hours=30), 2, change=1.5),
            "price": rows(start, 24, mean=0.10) + rows(start + DAY, 24, mean=0.20),
            "move": rows(start + DAY, 24, mean=0.05),
        }
    )
    result = summarize(store, days(start, 7), NOW, "main", "price", "move", ["sauna", "idle"])
    assert result["steps"][0] == {"kwh": 48, "cost": pytest.approx(4.8), "priced": 48, "move": 0, "moved": 0, "tax": 0}
    assert result["steps"][1] == {
        "kwh": 48,
        "cost": pytest.approx(9.6),
        "priced": 48,
        "move": pytest.approx(2.4),
        "moved": 48,
        "tax": 0,
    }
    assert result["steps"][2:] == [None] * 5
    assert result["items"]["sauna"]["kwh"] == 3
    assert result["items"]["sauna"]["cost"] == pytest.approx(0.6)
    assert result["items"]["idle"]["kwh"] == 0
    assert result["first"] == start.timestamp() * 1000
    assert result["earlier"] is False


def test_the_hour_going_on_is_counted_once():
    """The short statistics fill only what the hours do not have yet."""
    start = NOW.replace(hour=0, minute=0)
    store = Store({"main": rows(start, 18, change=1.0)}, {"main": rows(NOW - timedelta(minutes=90), 18, 1 / 12, change=0.1)})
    result = summarize(store, [start, start + DAY], NOW, "main", None, None, [])
    assert result["steps"][0]["kwh"] == pytest.approx(18 + 6 * 0.1)
    assert result["steps"][0]["priced"] == 0


def test_a_power_sensor_and_a_counter_that_starts_again():
    """A meter without an energy sensor gives watts, and a negative change is not use."""
    start = NOW.replace(day=20, hour=0, minute=0)
    store = Store({"main": rows(start, 24, mean=500.0), "x": rows(start, 1, change=-7.0)})
    result = summarize(store, [start, start + DAY], NOW, "main", None, None, ["x"])
    assert result["steps"][0]["kwh"] == pytest.approx(12)
    assert result["items"]["x"]["kwh"] == 0


def test_a_year_is_read_in_parts_and_earlier_use_is_found():
    """A whole year is never in memory at once."""
    start = NOW.replace(year=2025, month=1, day=1, hour=0, minute=0)
    store = Store({"main": rows(start - timedelta(days=200), 1, change=1.0) + rows(start, 24 * 365, change=1.0)})
    result = summarize(store, [start, start + 180 * DAY, start + 365 * DAY], NOW, "main", None, None, [])
    assert [step["kwh"] for step in result["steps"]] == [180 * 24, 185 * 24]
    assert result["earlier"] is True
    assert max(end - begin for begin, end, period in store.asked if period == "hour") <= timedelta(days=31)
    assert not [1 for *_, period in store.asked if period == "5minute"]


async def test_command_without_a_database(hass, hass_ws_client):
    """Without the recorder the card is told so."""
    assert await async_setup_component(hass, "sahkotaulu", {})
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "sahkotaulu/receipt", "main": "sensor.bought", "edges": [1, 2]})
    assert (await client.receive_json())["error"]["code"] == "not_found"


def test_the_tax_of_each_hour():
    """A new tax counts from its first hour."""
    start = NOW.replace(day=1, hour=0, minute=0)
    store = Store(
        {"main": rows(start, 48, change=1.0), "price": rows(start, 48, mean=0.2), "move": rows(start, 48, mean=0.05)}
    )
    taxes = [(0.0, 0.02), ((start + DAY).timestamp(), 0.03)]
    result = summarize(store, [start, start + 2 * DAY], NOW, "main", "price", "move", [], taxes)
    assert result["steps"][0]["tax"] == pytest.approx(24 * 0.02 + 24 * 0.03)
