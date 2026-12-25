"""The blueprints inside Home Assistant."""

import shutil
from pathlib import Path

import pytest
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_fire_time_changed, async_mock_service

SOURCE = Path(__file__).parent.parent / "blueprints" / "automation" / "sahkotaulu"


@pytest.fixture
def blueprints(hass, tmp_path):
    """Use a configuration folder that holds the blueprints."""
    hass.config.config_dir = str(tmp_path)
    shutil.copytree(SOURCE, tmp_path / "blueprints" / "automation" / "sahkotaulu")


async def start(hass, name, inputs):
    """Take a blueprint into use."""
    calls = async_mock_service(hass, "test", "act")
    config = {"use_blueprint": {"path": f"sahkotaulu/{name}.yaml", "input": inputs | {"actions": [{"action": "test.act"}]}}}
    assert await async_setup_component(hass, "automation", {"automation": config})
    await hass.async_block_till_done()
    assert hass.states.async_entity_ids("automation")
    return calls


async def test_low_free_current(hass, blueprints):
    hass.states.async_set("sensor.free", "10")
    calls = await start(hass, "vapaa_virta_vahissa", {"free_current": "sensor.free", "duration": {"seconds": 0}})
    hass.states.async_set("sensor.free", "unavailable")
    await hass.async_block_till_done()
    hass.states.async_set("sensor.free", "1")
    await hass.async_block_till_done()
    assert not calls
    hass.states.async_set("sensor.free", "9")
    hass.states.async_set("sensor.free", "1.5")
    await hass.async_block_till_done()
    assert len(calls) == 1


async def test_peak_coming(hass, blueprints, freezer):
    hass.states.async_set("sensor.f", "unavailable")
    freezer.move_to("2026-12-24 10:01:00+00:00")
    calls = await start(hass, "tehohuippu_tulossa", {"forecast": "sensor.f"})

    async def at(clock, value):
        hass.states.async_set("sensor.f", value)
        freezer.move_to(f"2026-12-24 {clock}+00:00")
        async_fire_time_changed(hass, dt_util.utcnow())
        await hass.async_block_till_done()
        return len(calls)

    assert await at("10:05:00.6", "9000") == 0  # too early in the hour
    assert await at("10:15:00.6", "unavailable") == 0
    assert await at("10:20:00.6", "7000") == 0
    assert await at("10:25:00.6", "9000") == 1
    assert await at("10:30:00.6", "9000") == 1  # once an hour
    assert await at("11:15:00.6", "9000") == 2
    await hass.services.async_call("automation", "turn_off", {"entity_id": "all"}, blocking=True)


async def test_neutral_fault(hass, blueprints):
    hass.states.async_set("binary_sensor.n", "off")
    calls = await start(hass, "nollavika", {"fault": "binary_sensor.n"})
    for value in ("unavailable", "off", "unknown", "off"):
        hass.states.async_set("binary_sensor.n", value)
        await hass.async_block_till_done()
    assert not calls
    hass.states.async_set("binary_sensor.n", "on")
    await hass.async_block_till_done()
    assert len(calls) == 1
