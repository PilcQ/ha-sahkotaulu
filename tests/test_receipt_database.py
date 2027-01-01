"""The receipt command with a real database."""

from datetime import date, timedelta

import pytest
from homeassistant.components.recorder.models import StatisticMeanType
from homeassistant.components.recorder.statistics import async_import_statistics
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.components.recorder.common import async_wait_recording_done

from custom_components.sahkotaulu.hour import HourTracker
from custom_components.sahkotaulu.peaks import PeakBook
from custom_components.sahkotaulu.power_fee import Hour


@pytest.fixture(autouse=True)
def _custom(recorder_mock, enable_custom_integrations):
    """Start the database before Home Assistant, and let it load the integration."""


async def test_command_reads_the_database(hass, hass_ws_client):
    """The card gets the sums from Home Assistant's own statistics."""
    assert await async_setup_component(hass, "sahkotaulu", {})
    start = dt_util.utcnow().replace(minute=0, second=0, microsecond=0) - timedelta(days=3)

    def meta(statistic_id, unit, unit_class, mean, total):
        return {
            "statistic_id": statistic_id,
            "source": "recorder",
            "name": None,
            "unit_of_measurement": unit,
            "unit_class": unit_class,
            "mean_type": mean,
            "has_sum": total,
        }

    hours = [start + timedelta(hours=n) for n in range(4)]
    energy = [{"start": at, "state": n * 1000.0, "sum": n * 1000.0} for n, at in enumerate(hours, 1)]
    async_import_statistics(hass, meta("sensor.bought", "Wh", "energy", StatisticMeanType.NONE, True), energy)
    price = [{"start": at, "mean": 0.25, "min": 0.25, "max": 0.25} for at in hours]
    async_import_statistics(hass, meta("sensor.price", "EUR/kWh", None, StatisticMeanType.ARITHMETIC, False), price)
    await async_wait_recording_done(hass)

    client = await hass_ws_client(hass)
    edges = [int(at.timestamp() * 1000) for at in (start, hours[2], start + timedelta(days=1))]
    ask = {"type": "sahkotaulu/receipt", "main": "sensor.bought", "price": "sensor.price"}
    await client.send_json_auto_id({**ask, "edges": edges})
    answer = await client.receive_json()
    assert answer["success"], answer
    assert [step["kwh"] for step in answer["result"]["steps"]] == [2, 2]
    assert [step["cost"] for step in answer["result"]["steps"]] == [0.5, 0.5]
    assert answer["result"]["earlier"] is False

    for wrong in (edges[::-1], [0, edges[0]], edges[:1]):
        await client.send_json_auto_id({**ask, "edges": wrong})
        assert not (await client.receive_json())["success"]


async def test_command_tells_the_contracts_of_the_meter(hass, hass_ws_client):
    """The meter is found by the sensor of the card."""
    assert await async_setup_component(hass, "sahkotaulu", {})
    past = {"company": "Vanha", "contract": "spot", "month": 1.0, "margin": 0.0, "until": "2026-03-15"}
    now = {"price_source": "fixed", "price_fixed": 9.0, "price_seller": "Uusi", "price_month": 2.0}
    entry = MockConfigEntry(domain="sahkotaulu", options={**now, "contract_history": {"elec": [past]}})
    entry.add_to_hass(hass)
    sensor = er.async_get(hass).async_get_or_create("sensor", "sahkotaulu", "x", config_entry=entry)
    client = await hass_ws_client(hass)
    edges = [round(dt_util.start_of_local_day(date(2026, month, 1)).timestamp() * 1000) for month in (3, 4)]
    await client.send_json_auto_id({"type": "sahkotaulu/receipt", "main": sensor.entity_id, "edges": edges})
    result = (await client.receive_json())["result"]
    assert [term["company"] for term in result["terms"]["elec"]] == ["Vanha", "Uusi"] and result["terms"]["move"] == []
    assert [change["side"] for change in result["changes"]] == ["elec"]


async def test_highest_hours_are_filled_from_the_statistics(hass, freezer):
    """A new version knows the months before it. What was measured stays."""
    now = dt_util.utcnow().replace(month=6, day=15, hour=12, minute=30, second=0, microsecond=0)
    freezer.move_to(now)
    entry = MockConfigEntry(domain="sahkotaulu", unique_id="meter", data={"role": "main"})
    entry.add_to_hass(hass)
    registry = er.async_get(hass)
    sensor = registry.async_get_or_create("sensor", "sahkotaulu", "meter_power_import", config_entry=entry)
    meta = {
        "statistic_id": sensor.entity_id,
        "source": "recorder",
        "name": None,
        "unit_of_measurement": "W",
        "unit_class": "power",
        "mean_type": StatisticMeanType.ARITHMETIC,
        "has_sum": False,
    }
    start = now.replace(minute=0) - timedelta(days=60)
    rows = [{"start": start + timedelta(hours=n), "mean": watts} for n, watts in enumerate((3000, 9000))]
    async_import_statistics(hass, meta, rows)
    await async_wait_recording_done(hass)

    book = PeakBook(hass, entry, HourTracker())
    measured = Hour(int(start.timestamp()), 4.0)
    book.add(measured)
    await book.async_fill()
    assert book.hours == [measured, Hour(int(start.timestamp()) + 3600, 9.0, estimated=True)]
    again = PeakBook(hass, entry, HourTracker())
    await again.async_load()
    assert again.hours == book.hours and again._filled
