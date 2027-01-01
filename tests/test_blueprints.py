"""The blueprints inside Home Assistant."""

import asyncio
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


@pytest.mark.parametrize(
    ("phases", "amps", "change", "wanted"),
    [
        ("1", "10", 0.5, 12),
        ("1", "10", -0.5, 7),
        ("1", "10", -5, 6),
        ("1", "10", 9, 16),
        ("3", "10", 3, 14),
        ("1", "10", 0.1, None),
    ],
)
async def test_car_charging_stays_under_the_ceiling(hass, blueprints, freezer, phases, amps, change, wanted):
    freezer.move_to("2027-01-04 10:00:30+00:00")
    calls = async_mock_service(hass, "number", "set_value")
    inputs = {"room": "sensor.room", "current": "number.amps", "phases": phases}
    config = {"use_blueprint": {"path": "sahkotaulu/autonlataus_katon_alla.yaml", "input": inputs}}
    assert await async_setup_component(hass, "automation", {"automation": config})

    async def at(clock, amps, change):
        hass.states.async_set("number.amps", amps)
        hass.states.async_set("sensor.room", "5000", {"change_kw": change})
        freezer.move_to(f"2027-01-04 {clock}+00:00")
        async_fire_time_changed(hass, dt_util.utcnow())
        await hass.async_block_till_done()
        return [call.data["value"] for call in calls]

    assert await at("10:01:00.6", "unavailable", change) == []
    assert await at("10:02:00.6", amps, None) == []
    assert await at("10:03:00.6", amps, change) == ([] if wanted is None else [wanted])
    await hass.services.async_call("automation", "turn_off", {"entity_id": "all"}, blocking=True)


APPLE, ANDROID, GONE = "Oma iPhone", "Galaxy A15", "Vanha puhelin"


@pytest.fixture
async def phones(hass):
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
    yield ids, calls
    await hass.services.async_call("automation", "turn_off", {"entity_id": "all"}, blocking=True)


async def settle():
    """Let the automation run. async_block_till_done would wait for its two minutes as well."""
    for _ in range(100):
        await asyncio.sleep(0)


async def warn(hass, phones, **inputs):
    """Take the neutral fault blueprint into use on all phones."""
    hass.states.async_set("binary_sensor.n", "off")
    inputs = {"fault": "binary_sensor.n", "phones": list(phones[0].values())} | inputs
    return await start(hass, "nollavika", inputs)


async def state(hass, value):
    hass.states.async_set("binary_sensor.n", value)
    await settle()


async def try_out(hass):
    await hass.services.async_call("automation", "trigger", {"entity_id": "all"})
    await settle()


async def later(hass, freezer, minutes=2):
    freezer.tick(minutes * 60 + 1)
    async_fire_time_changed(hass)
    await settle()


async def acknowledge(hass, data):
    """Press the last button of a notification."""
    hass.bus.async_fire("mobile_app_notification_action", {"action": data["data"]["actions"][-1]["action"]})
    await settle()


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
    # Nobody may be told to reach over live metal
    assert "vain, jos pääset siihen koskematta metalliosiin" in apple["message"]
    assert "3. Soita verkkoyhtiösi vikapalveluun: 0800 000 000\n4. " in apple["message"]
    assert "KOKEILU" not in str(apple)
    assert apple["data"]["push"]["sound"] == {"name": "default", "critical": 1, "volume": 1.0}
    assert apple["data"]["actions"] == [
        {"action": "CALL", "title": "Soita vikapalveluun", "uri": "tel:0800000000"},
        {"action": "SAHKOTAULU_KUITTAA", "title": "Kuittaa"},
    ]
    assert android["data"]["actions"][0] | {"title": ""} == {
        "action": "URI",
        "title": "",
        "uri": "deep-link://tel:0800000000",
    }
    assert android["data"]["channel"] == "alarm_stream" and android["data"]["ttl"] == 0
    assert "push" not in android["data"]


@pytest.mark.parametrize(
    ("typed", "company", "known", "call"),
    [
        ("", "Oma Verkko Oy", "0800 111 111", ": Oma Verkko Oy, 0800 111 111"),
        ("0800111111", "Oma Verkko Oy", "0800 111 111", ": Oma Verkko Oy, 0800111111"),
        # The number may be that of another company, so this one is not named with it
        ("0800 222 222", "Oma Verkko Oy", "0800 111 111", ": 0800 222 222"),
        ("0800 222 222", "Oma Verkko Oy", None, ": 0800 222 222"),
        ("", "Oma Verkko Oy", None, ": Oma Verkko Oy."),
        ("", None, "0800 111 111", ": 0800 111 111"),
        ("", None, None, "."),
    ],
)
async def test_neutral_fault_calls_the_company_in_the_settings(hass, blueprints, phones, typed, company, known, call):
    await warn(hass, phones, phone_number=typed)
    hass.states.async_set("binary_sensor.n", "on", {"grid_company": company, "fault_service_number": known})
    await settle()
    data = phones[1][APPLE][0].data
    assert f"3. Soita verkkoyhtiösi vikapalveluun{call}\n4. " in data["message"]
    uris = [action.get("uri") for action in data["data"]["actions"]]
    number = (typed or known or "").replace(" ", "")
    assert uris == ([f"tel:{number}", None] if number else [None])


async def test_neutral_fault_repeats_until_acknowledged(hass, blueprints, phones, freezer):
    apple, android = phones[1].values()
    own = await warn(hass, phones, phone_number="0800 000 000")
    await state(hass, "on")
    await later(hass, freezer)
    # Power cut or the voltages back to normal: it still waits for somebody
    await state(hass, "unavailable")
    await later(hass, freezer)
    assert len(apple) == len(android) == 3 and len(own) == 1
    hass.bus.async_fire("mobile_app_notification_action", {"action": "SOMETHING_ELSE"})
    await settle()
    assert len(apple) == 3
    await acknowledge(hass, apple[-1].data)
    assert len(apple) == len(android) == 4
    quiet = apple[-1].data
    assert quiet["title"].startswith("Kuitattu") and "Vaara ei ole ohi" in quiet["message"]
    assert "2. Katkaise" in quiet["message"] and "0800 000 000" in quiet["message"]
    assert quiet["data"]["push"] == {"sound": "none"}
    assert [button["action"] for button in quiet["data"]["actions"]] == ["CALL"]
    assert "channel" not in android[-1].data["data"]
    await later(hass, freezer)
    assert len(apple) == 4
    # A new fault warns again
    await state(hass, "off")
    await state(hass, "on")
    assert len(apple) == 5 and "critical" in str(apple[-1].data)


async def test_neutral_fault_ends_within_an_hour(hass, blueprints, phones, freezer):
    apple = phones[1][APPLE]
    await warn(hass, phones)
    await state(hass, "on")
    for _ in range(40):
        await later(hass, freezer)
    assert len(apple) == 30


async def test_real_fault_during_a_trial(hass, blueprints, phones, freezer):
    apple = phones[1][APPLE]
    own = await warn(hass, phones)
    await try_out(hass)
    await state(hass, "on")
    assert [call.data["title"][:7] for call in apple] == ["KOKEILU", "Mahdoll"] and len(own) == 1
    await acknowledge(hass, apple[0].data)  # ends only the trial
    assert apple[-1].data["title"] == "KOKEILU: kuittaus toimii"
    await later(hass, freezer)
    assert apple[-1].data["title"] == "Mahdollinen nollavika" and len(apple) == 4


async def test_neutral_fault_trial(hass, blueprints, phones, freezer):
    calls = phones[1]
    own = await warn(hass, phones)
    await try_out(hass)
    first = calls[APPLE][0].data
    assert first["title"].startswith("KOKEILU") and first["message"].startswith("Tämä on kokeilu")
    assert "Huomaa" not in first["message"] and len(first["data"]["actions"]) == 1
    for _ in range(5):
        await later(hass, freezer)
    assert len(calls[APPLE]) == 3
    calls[APPLE].clear()
    await state(hass, "unavailable")
    await try_out(hass)
    assert "sensorilla ei ole nyt tietoa" in calls[APPLE][0].data["message"]
    assert not own
    await state(hass, "on")
    assert len(own) == 1
    # Run by hand during a fault: still a real warning, and a trial never replaces a real one
    await try_out(hass)
    assert "KOKEILU" not in str(calls[APPLE][2].data)
    assert first["data"]["tag"] != calls[APPLE][2].data["data"]["tag"]


async def test_expensive_hour_tells_the_phones(hass, blueprints, phones, freezer):
    ids, calls = phones
    freezer.move_to("2027-01-04 10:20:00+00:00")
    facts = {"forecast_kw": 9.42, "ceiling_kw": 8.0, "remaining_minutes": 40, "extra_cost_eur": 3.188, "simulated": False}
    hass.states.async_set("binary_sensor.w", "off", facts)
    for name, watts in (("Kiuas", "6000"), ("Liesi", "900"), ("Auto", "unavailable")):
        hass.states.async_set(f"sensor.{name.lower()}", watts, {"phase_watts": [1, 1, 1], "appliance": name})
    own = await start(hass, "kallis_tunti_ilmoitus", {"warning": "binary_sensor.w", "phones": list(ids.values())})

    async def turn(value):
        hass.states.async_set("binary_sensor.w", value, facts)
        await settle()

    await turn("on")
    assert len(own) == 1
    sent = [got[0].data for got in calls.values()]
    assert sent[0]["title"] == sent[1]["title"] == "Kallis tunti tulossa"
    assert sent[0]["message"] == (
        "Ennuste 9,4 kW, katto 8,0 kW. Tehomaksu nousisi noin 3,19 €. Eniten vie nyt Kiuas. "
        "Siirrä jokin iso laite seuraavaan tuntiin, se alkaa 40 min päästä."
    )
    await turn("off")
    await turn("on")
    assert len(calls[APPLE]) == 1  # once an hour
    freezer.move_to("2027-01-04 11:20:00+00:00")
    await turn("off")
    await turn("on")
    assert len(calls[APPLE]) == 2


async def test_expensive_hour_trial(hass, blueprints, phones):
    hass.states.async_set("binary_sensor.w", "off")
    inputs = {"warning": "binary_sensor.w", "phones": list(phones[0].values()), "language": "en"}
    own = await start(hass, "kallis_tunti_ilmoitus", inputs)
    await try_out(hass)
    sent = phones[1][ANDROID][0].data
    assert sent["title"] == "TRIAL: Expensive hour ahead" and sent["message"] == "This is a trial, nothing needs to be done."
    assert not own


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
    assert lines[1:6] == [f"{n}. {said[f'n{n}']}{'.' if n == 3 else ''}" for n in range(1, 6)]


async def test_card_finds_the_neutral_fault_automation(hass, blueprints, phones, hass_ws_client):
    """The card looks for the automation of the sensor and for the phones in its blueprint."""
    assert await async_setup_component(hass, "search", {})
    await warn(hass, phones)
    client = await hass_ws_client(hass)

    async def ask(message):
        await client.send_json_auto_id(message)
        return (await client.receive_json())["result"]

    related = {"type": "search/related"}
    [automation] = (await ask(related | {"item_type": "entity", "item_id": "binary_sensor.n"}))["automation"]
    [path] = (await ask(related | {"item_type": "automation", "item_id": automation}))["automation_blueprint"]
    metadata = (await ask({"type": "blueprint/list", "domain": "automation"}))[path]["metadata"]
    assert "phones" in metadata["input"] and metadata["source_url"].endswith("/nollavika.yaml")
