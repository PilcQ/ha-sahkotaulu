"""The receipt command with a real database."""

from datetime import timedelta

import pytest
from homeassistant.components.recorder.models import StatisticMeanType
from homeassistant.components.recorder.statistics import async_import_statistics
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.components.recorder.common import async_wait_recording_done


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
