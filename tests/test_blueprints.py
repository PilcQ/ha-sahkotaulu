"""The blueprints inside Home Assistant."""

import re
import shutil
from pathlib import Path

import pytest
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from homeassistant.util import slugify
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed, async_mock_service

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


APPLE, ANDROID, GONE = "Oma iPhone", "Galaxy A15", "Vanha puhelin"


@pytest.fixture
def phones(hass):
    """Two phones that can be notified and one that no longer can."""
    entry = MockConfigEntry(domain="mobile_app")
    entry.add_to_hass(hass)
    ids, calls = {}, {}
    for name, maker in ((GONE, "Apple"), (APPLE, "Apple"), (ANDROID, "samsung")):
        device = dr.async_get(hass).async_get_or_create(
            config_entry_id=entry.entry_id, identifiers={("mobile_app", name)}, name=name, manufacturer=maker
        )
        ids[name] = device.id
        if name != GONE:
            er.async_get(hass).async_get_or_create("notify", "mobile_app", name, device_id=device.id, config_entry=entry)
            calls[name] = async_mock_service(hass, "notify", f"mobile_app_{slugify(name)}")
    return ids, calls


async def warn(hass, phones, **inputs):
    """Take the neutral fault blueprint into use on all phones."""
    hass.states.async_set("binary_sensor.n", "off")
    inputs = {"fault": "binary_sensor.n", "phones": list(phones[0].values())} | inputs
    return await start(hass, "nollavika", inputs)


async def state(hass, value):
    hass.states.async_set("binary_sensor.n", value)
    await hass.async_block_till_done()


async def try_out(hass):
    await hass.services.async_call("automation", "trigger", {"entity_id": "all"}, blocking=True)
    await hass.async_block_till_done()


async def test_neutral_fault(hass, blueprints, phones):
    calls = phones[1]
    own = await warn(hass, phones, phone_number=" 0800 000 000 ")
    for value in ("unavailable", "off", "unknown", "off"):
        await state(hass, value)
    assert not own and not any(calls.values())
    await state(hass, "on")
    # The phone that is gone comes first in the list and must not keep the others from being warned
    assert [len(got) for got in calls.values()] == [1, 1]
    assert len(own) == 1
    apple, android = (got[0].data for got in calls.values())
    assert apple["title"] == android["title"] == "Mahdollinen nollavika"
    assert apple["message"].startswith("Tämä voi olla hengenvaarallista.\n1. Älä koske")
    assert "3. Soita verkkoyhtiösi vikapalveluun. 0800 000 000\n4. " in apple["message"]
    assert "KOKEILU" not in str(apple)
    assert apple["data"]["push"]["sound"] == {"name": "default", "critical": 1, "volume": 1.0}
    assert apple["data"]["actions"] == [{"action": "CALL", "title": "Soita vikapalveluun", "uri": "tel:0800000000"}]
    assert android["data"]["actions"][0] | {"title": ""} == {
        "action": "URI",
        "title": "",
        "uri": "deep-link://tel:0800000000",
    }
    assert android["data"]["channel"] == "alarm_stream" and android["data"]["ttl"] == 0
    assert "push" not in android["data"]


async def test_neutral_fault_trial(hass, blueprints, phones):
    calls = phones[1]
    own = await warn(hass, phones)
    await try_out(hass)
    first = calls[APPLE][0].data
    assert first["title"].startswith("KOKEILU") and first["message"].startswith("Tämä on kokeilu")
    assert "Huomaa" not in first["message"] and "actions" not in first["data"]
    await state(hass, "unavailable")
    await try_out(hass)
    assert "sensorilla ei ole nyt tietoa" in calls[APPLE][1].data["message"]
    assert not own
    await state(hass, "on")
    assert len(own) == 1
    # Run by hand during a fault: still a real warning, and a trial never replaces a real one
    await try_out(hass)
    assert "KOKEILU" not in str(calls[APPLE][3].data)
    assert first["data"]["tag"] != calls[APPLE][3].data["data"]["tag"]


@pytest.mark.parametrize("language", ["fi", "en"])
async def test_neutral_fault_says_what_the_card_says(hass, blueprints, phones, language):
    await warn(hass, phones, language=language)
    await state(hass, "on")
    data = phones[1][APPLE][0].data
    card = (SOURCE.parents[2] / "custom_components/sahkotaulu/frontend/sahkotaulu-cards.js").read_text("utf-8")
    card = card[card.index(f"    {language}: {{") :]
    said = {
        key: re.search(rf'\b{key}: "([^"]+)"', card)[1] for key in ("neutral", "neutralWhy", "n1", "n2", "n3", "n4", "n5")
    }
    assert data["title"] == said["neutral"]
    lines = data["message"].split("\n")
    assert said["neutralWhy"].endswith(lines[0])
    assert lines[1:] == [f"{n}. {said[f'n{n}']}" for n in range(1, 6)]
