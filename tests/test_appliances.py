"""The card's commands, sensors, storage and removal of appliances."""

import time

import pytest
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from custom_components.sahkotaulu.diagnostics import async_get_config_entry_diagnostics

LOW, HIGH = (300.0, 200.0, 200.0), (2300.0, 2200.0, 2200.0)


@pytest.fixture
async def device(hass, reader, entry):
    """Set the meter up and return its device."""
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)[0].id


async def act(client, device, action, **more):
    """Send a command, skip events and return the answer."""
    await client.send_json_auto_id({"type": "sahkotaulu/appliances/act", "device_id": device, "action": action, **more})
    while (answer := await client.receive_json())["type"] != "result":
        pass
    return answer


async def teach(client, device, entry, name="Kiuas"):
    """Teach an appliance that is now on."""
    learner, now = entry.runtime_data.learner, time.time()
    learner._steps.__init__()
    learner.add(now - 60, LOW, True)
    learner.add(now - 50, LOW, True)
    answer = await act(client, device, "teach", name=name)
    assert answer["success"], answer
    learner.lesson.started = now - 45
    for ago in (40, 30, 20):
        learner.add(now - ago, HIGH, True)
    assert (await act(client, device, "confirm"))["success"]


async def test_teach_rename_and_forget(hass, entry, device, hass_ws_client):
    """An appliance gets sensors, keeps them over a rename and loses them when forgotten."""
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "sahkotaulu/appliances/subscribe", "device_id": device})
    assert (await client.receive_json())["success"]
    assert (await client.receive_json())["event"] == {"appliances": [], "questions": [], "lesson": None}
    assert not (await act(client, device, "confirm"))["success"]

    await teach(client, device, entry)
    await hass.async_block_till_done()
    (row,) = entry.runtime_data.book.state()["appliances"]
    assert row["name"] == "Kiuas"
    state = hass.states.get(row["power"])
    assert float(state.state) == 6000
    assert state.attributes["estimated"] is True
    assert state.attributes["appliance"] == "Kiuas"
    assert hass.states.get(row["energy"]).attributes["state_class"] == "total"

    assert (await act(client, device, "rename", load_id=row["id"], name="Saunan kiuas"))["success"]
    await hass.async_block_till_done()
    renamed = entry.runtime_data.book.state()["appliances"][0]
    assert renamed["power"] == row["power"]
    assert hass.states.get(row["power"]).attributes["appliance"] == "Saunan kiuas"
    assert float(hass.states.get(row["power"]).state) == 6000

    assert (await act(client, device, "wrong", load_id=row["id"]))["success"]
    assert float(hass.states.get(row["power"]).state) == 0
    assert (await act(client, device, "forget", load_id=row["id"]))["success"]
    await hass.async_block_till_done()
    assert hass.states.get(row["power"]) is None
    assert er.async_get(hass).async_get(row["energy"]) is None


async def test_only_admin_changes(hass, device, hass_ws_client, hass_read_only_access_token):
    """Others see the appliances but do not change them."""
    client = await hass_ws_client(hass, hass_read_only_access_token)
    assert (await act(client, device, "teach", name="Kiuas"))["error"]["code"] == "unauthorized"


async def test_diagnostics_have_no_names(hass, entry, device, hass_ws_client):
    """The names that the user gave stay at home."""
    await teach(await hass_ws_client(hass), device, entry, "Matin huone")
    text = str(await async_get_config_entry_diagnostics(hass, entry))
    assert "Matin huone" not in text
    assert "'named': True" in text


async def test_storage_goes_with_the_meter(hass, entry, device, hass_ws_client, hass_storage):
    """Removing the meter removes what was learned."""
    await teach(await hass_ws_client(hass), device, entry)
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    key = f"sahkotaulu.{entry.entry_id}"
    assert hass_storage[key]["data"]["appliances"][0]["name"] == "Kiuas"
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert key not in hass_storage


async def test_open_card_survives_a_reload(hass, entry, device, hass_ws_client):
    """A card that is open while the meter loads again never hears that the meter cannot learn."""
    client = await hass_ws_client(hass)
    await teach(client, device, entry)
    await client.send_json_auto_id({"type": "sahkotaulu/appliances/subscribe", "device_id": device})
    assert (await client.receive_json())["success"]
    await client.receive_json()
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert (await client.receive_json())["event"]["appliances"][0]["name"] == "Kiuas"


async def test_sensors_without_an_appliance_are_removed(hass, entry, device, hass_ws_client):
    """Lost storage must not leave dead sensors on the cards."""
    await teach(await hass_ws_client(hass), device, entry)
    await hass.async_block_till_done()
    power = entry.runtime_data.book.state()["appliances"][0]["power"]
    entry.runtime_data.learner.appliances.clear()
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert er.async_get(hass).async_get(power) is None
