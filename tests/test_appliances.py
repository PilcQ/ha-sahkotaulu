"""The card's commands, sensors, storage and removal of appliances."""

import time
from dataclasses import replace
from datetime import timedelta

import pytest
from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import flush_store

from custom_components.sahkotaulu.appliances import icon_of
from custom_components.sahkotaulu.diagnostics import async_get_config_entry_diagnostics
from custom_components.sahkotaulu.learn import Load

from .conftest import UUID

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
    assert (await client.receive_json())["event"] == {
        "appliances": [],
        "questions": [],
        "strangers": [],
        "unknown": [],
        "smallest": 500,
        "background": [],
        "lesson": None,
        "meter": None,
    }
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


async def test_icon_comes_from_the_name_until_the_user_chooses(hass, entry, device, hass_ws_client):
    """The sensor and the card show the same icon, and it is remembered."""
    client = await hass_ws_client(hass)
    await teach(client, device, entry, "Kahvinkeitin")
    await hass.async_block_till_done()

    def shown():
        load = entry.runtime_data.book.state()["appliances"][0]
        assert hass.states.get(load["power"]).attributes["icon"] == load["icon"]
        return load["icon"], load["own_icon"]

    load_id = entry.runtime_data.learner.appliances[0].id
    assert shown() == ("mdi:coffee-maker", False)
    assert (await act(client, device, "icon", load_id=load_id, icon="mdi:pump"))["success"]
    await hass.async_block_till_done()
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert shown() == ("mdi:pump", True)
    assert not (await act(client, device, "icon", load_id=load_id, icon="pump"))["success"]
    assert (await act(client, device, "icon", load_id=load_id))["success"]
    await hass.async_block_till_done()
    assert shown() == ("mdi:coffee-maker", False)


async def test_appliance_is_left_in_the_background_and_taken_back(hass, entry, device, hass_ws_client):
    """Its sensors stay, but they tell nothing and the cards leave them out."""
    client = await hass_ws_client(hass)
    await teach(client, device, entry)
    await hass.async_block_till_done()
    book = entry.runtime_data.book
    shown = book.state()["appliances"][0]
    assert (await act(client, device, "mute", load_id=shown["id"]))["success"]
    await hass.async_block_till_done()
    state = book.state()
    assert state["appliances"] == [] and [x["name"] for x in state["background"]] == ["Kiuas"]
    for kind in ("power", "energy"):
        sensor = hass.states.get(shown[kind])
        assert sensor.state == "unknown" and sensor.attributes["background"]
    assert (await act(client, device, "unmute", load_id=shown["id"]))["success"]
    await hass.async_block_till_done()
    assert hass.states.get(shown["power"]).state != "unknown"
    assert book.state()["background"] == []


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


async def test_group_of_lights_and_sensors(hass, entry, device, hass_ws_client):
    """Lights with a given power and a measured sensor make one appliance with its own sensors."""
    client = await hass_ws_client(hass)
    hass.states.async_set("light.hall", "on", {"brightness": 51})
    hass.states.async_set("sensor.tv", "0.1", {"unit_of_measurement": "kW", "device_class": "power"})
    hass.states.async_set("switch.lamp", "unavailable")
    chosen = {"light.hall": 50, "sensor.tv": None, "switch.lamp": 20}
    assert (await act(client, device, "gather", name="Valaistus", entities=chosen))["success"]
    await hass.async_block_till_done()
    (row,) = entry.runtime_data.book.state()["appliances"]
    assert row["now"] == pytest.approx(110)
    assert [part["now"] for part in row["parts"]] == [pytest.approx(10), pytest.approx(100), None]
    state = hass.states.get(row["power"])
    assert (float(state.state), state.attributes["running"], state.attributes["estimated"]) == (110, True, True)
    assert state.attributes["phase_watts"] is None  # nobody knows the phase of a light

    assert (await act(client, device, "forget", load_id=row["parts"][2]["id"]))["success"]
    assert (await act(client, device, "rename", load_id=row["parts"][0]["id"], name="Eteinen"))["success"]
    parts = entry.runtime_data.book.state()["appliances"][0]["parts"]
    assert [part["name"] for part in parts] == ["Eteinen", None]
    assert not (await act(client, device, "gather", name="X", entities={"climate.a": None}))["success"]
    assert "light.hall" not in str(await async_get_config_entry_diagnostics(hass, entry))


async def test_taught_appliance_becomes_a_part(hass, entry, device, hass_ws_client):
    """Joining removes the sensors of the part and keeps those of the whole."""
    client = await hass_ws_client(hass)
    await teach(client, device, entry)
    hass.states.async_set("light.hall", "on")
    assert (await act(client, device, "gather", name="Kylpyhuone", entities={"light.hall": 30}))["success"]
    await hass.async_block_till_done()
    sauna, room = entry.runtime_data.book.state()["appliances"]
    assert not (await act(client, device, "join", load_id=room["id"], to=room["id"]))["success"]
    assert (await act(client, device, "join", load_id=sauna["id"], to=room["id"]))["success"]
    await hass.async_block_till_done()
    (room,) = entry.runtime_data.book.state()["appliances"]
    assert room["now"] == 6030
    assert hass.states.get(sauna["power"]) is None
    assert float(hass.states.get(room["power"]).state) == 6030


async def test_unknown_runs_are_stored(hass, entry, device, hass_storage):
    """A restart must not forget what has run without a name."""
    entry.runtime_data.learner.findings.append(Load((1100.0, 1100.0, 1100.0), runs=[[time.time() - 900, 800.0]]))
    entry.runtime_data.async_update_listeners()
    await flush_store(entry.runtime_data.book._store)
    assert len(hass_storage[f"sahkotaulu.{entry.entry_id}"]["data"]["findings"]) == 1


async def test_unknown_load_can_be_removed(hass, entry, device, hass_ws_client):
    """Its runs go away, and the same load starts from the beginning when it runs again."""
    client = await hass_ws_client(hass)
    learner, now = entry.runtime_data.learner, time.time()
    learner.findings = [Load((0.0, 2000.0, 0.0), runs=[(now - 9000, 600)]), Load((900.0, 0.0, 0.0), runs=[(now - 9000, 60)])]
    gone, kept = learner.findings
    assert (await act(client, device, "forget", load_id=gone.id))["success"]
    assert learner.findings == [kept]
    assert [row["id"] for row in entry.runtime_data.book.state()["unknown"]] == [kept.id]
    assert not (await act(client, device, "forget", load_id=gone.id))["success"]

    learner._steps.__init__()
    for ago in (60, 50, 40):
        learner.add(now - ago, LOW, True)
    for ago in (30, 20, 10):
        learner.add(now - ago, (300.0, 2200.0, 200.0), True)
    again = next(load for load in learner.findings if load is not kept)
    assert again.since is not None
    assert again.runs == []


async def test_restart_keeps_the_energy_of_a_run(hass, entry, device, hass_ws_client, hass_storage):
    """A restart of Home Assistant does not unload the entry, so it is stored when Home Assistant stops."""
    client = await hass_ws_client(hass)
    await teach(client, device, entry)
    entry.runtime_data.learner.appliances[0].kwh = 1.25
    await client.close()
    hass.bus.async_fire(EVENT_HOMEASSISTANT_STOP)
    await hass.async_block_till_done()
    (stored,) = (row for key, row in hass_storage.items() if key.startswith("sahkotaulu."))
    assert stored["data"]["appliances"][0]["kwh"] == 1.25


async def test_highest_hour_tells_what_ran(hass, entry, device, hass_ws_client):
    """The month's highest hour keeps the ids of the appliances that ran in it."""
    client = await hass_ws_client(hass)
    await teach(client, device, entry)
    coordinator = entry.runtime_data
    load = coordinator.learner.appliances[0]
    hour = int(dt_util.start_of_local_day().timestamp()) + 3600
    load.runs, load.since = [[hour + 600, 1800.0]], None  # it does not run now, whatever the time is
    peak = er.async_get(hass).async_get_entity_id("sensor", "sahkotaulu", f"{UUID}_month_peak")
    coordinator.async_set_updated_data(replace(coordinator.data, finished_hours=((hour, 7300.0),)))
    assert hass.states.get(peak).attributes["appliances"] == [load.id]
    coordinator.async_set_updated_data(replace(coordinator.data, finished_hours=((hour + 3600, 7400.0),)))
    assert hass.states.get(peak).attributes["appliances"] == []
    coordinator.async_set_updated_data(replace(coordinator.data, finished_hours=((hour + 7200, 900.0),)))
    assert float(hass.states.get(peak).state) == 7400


async def test_appliance_is_a_device_behind_the_meter(hass, entry, device, hass_ws_client):
    """Names begin with the appliance, not with the meter. The device goes with the appliance."""
    client = await hass_ws_client(hass)
    await teach(client, device, entry)
    await hass.async_block_till_done()
    load = entry.runtime_data.learner.appliances[0]
    registry, devices = er.async_get(hass), dr.async_get(hass)
    power, energy = (
        registry.async_get_entity_id("sensor", "sahkotaulu", f"{UUID}_appliance_{load.id}_{kind}")
        for kind in ("power", "energy")
    )
    own = registry.async_get(power).device_id
    assert registry.async_get(energy).device_id == own != device
    assert devices.async_get(own).via_device_id == device
    assert hass.states.get(power).name == "Kiuas"
    assert hass.states.get(energy).name == "Kiuas Energy"
    assert (await act(client, device, "rename", load_id=load.id, name="Sauna"))["success"]
    await hass.async_block_till_done()
    assert hass.states.get(energy).name == "Sauna Energy"
    assert (await act(client, device, "forget", load_id=load.id))["success"]
    await hass.async_block_till_done()
    assert devices.async_get(own) is None and registry.async_get(power) is None
    assert devices.async_get(device)


async def test_sensors_of_an_older_version_move_to_the_device(hass, reader, entry, hass_storage):
    """Entity ids, and the names and areas that the user has chosen, stay when the sensors get a device of their own."""
    registry, devices = er.async_get(hass), dr.async_get(hass)
    meter = devices.async_get_or_create(config_entry_id=entry.entry_id, identifiers={("sahkotaulu", UUID)}, name="Meter")
    hall = ar.async_get(hass).async_create("Hall")
    for kind in ("power", "energy"):
        registry.async_get_or_create(
            "sensor",
            "sahkotaulu",
            f"{UUID}_appliance_a1_{kind}",
            suggested_object_id=f"meter_kettle_{kind}",
            config_entry=entry,
            device_id=meter.id,
            translation_key=f"appliance_{kind}",
        )
    registry.async_update_entity("sensor.meter_kettle_energy", name="My kettle", area_id=hall.id)
    kettle = Load((0.0, 2000.0, 0.0), id="a1", name="Kettle", kwh=4.5)
    hass_storage[f"sahkotaulu.{entry.entry_id}"] = {
        "version": 1,
        "key": f"sahkotaulu.{entry.entry_id}",
        "data": {"saved": time.time(), "appliances": [kettle.as_dict()], "findings": []},
    }
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    power, energy = registry.async_get("sensor.meter_kettle_power"), registry.async_get("sensor.meter_kettle_energy")
    assert power.device_id == energy.device_id != meter.id
    assert devices.async_get(power.device_id).via_device_id == meter.id
    assert hass.states.get("sensor.meter_kettle_power").name == "Kettle"
    assert float(hass.states.get("sensor.meter_kettle_energy").state) == 4.5
    assert energy.name == "My kettle" and energy.area_id == hall.id
    assert hass.states.get("sensor.meter_kettle_energy").name == "My kettle"


async def test_smallest_new_appliance_is_an_option(hass, entry, device, hass_ws_client):
    """Smaller unknown loads are left out until the limit is lowered. Taught ones do not care."""
    client = await hass_ws_client(hass)
    await teach(client, device, entry)
    now = time.time()

    def unknown():
        return [row["total"] for row in entry.runtime_data.book.state()["unknown"]]

    book = entry.runtime_data.book
    book.learner.findings = [Load((0.0, watts, 0.0), runs=[(now - 9000, 600)]) for watts in (400.0, 900.0)]
    book.learner.appliances[0].watts = (350.0, 0.0, 0.0)
    assert unknown() == [900.0]
    for limit, shown in ((350, [400.0, 900.0]), (1000, [])):
        flow = await hass.config_entries.options.async_init(entry.entry_id)
        flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"next_step_id": "new_appliances"})
        await hass.config_entries.options.async_configure(flow["flow_id"], {"smallest_new": limit})
        await hass.async_block_till_done()
        assert unknown() == shown and entry.runtime_data.book.state()["smallest"] == limit
        assert len(entry.runtime_data.book.state()["appliances"]) == 1


async def test_typed_power_can_be_changed(hass, entry, device, hass_ws_client):
    """The appliance, its sensors and its energy stay. A meter tells its own power, so it has none to change."""
    client = await hass_ws_client(hass)
    hass.states.async_set("switch.garden", "on")
    hass.states.async_set("sensor.tv", "100", {"unit_of_measurement": "W", "device_class": "power"})
    chosen = {"switch.garden": 50, "sensor.tv": None}
    assert (await act(client, device, "gather", name="Valot", entities=chosen))["success"]
    await hass.async_block_till_done()
    book = entry.runtime_data.book
    book.learner.appliances[0].kwh = 2.0
    (before,) = book.state()["appliances"]
    lamp, meter = (part["id"] for part in before["parts"])
    assert (await act(client, device, "rate", load_id=lamp, watts=35))["success"]
    await hass.async_block_till_done()
    (after,) = book.state()["appliances"]
    assert (after["id"], after["power"], after["now"]) == (before["id"], before["power"], 135)
    assert after["parts"][0]["rated"] == 35
    assert float(hass.states.get(after["power"]).state) == 135
    assert book.learner.appliances[0].kwh == 2.0
    assert not (await act(client, device, "rate", load_id=meter, watts=35))["success"]
    assert not (await act(client, device, "rate", load_id=lamp, watts=0))["success"]
    assert not (await act(client, device, "rate", load_id=lamp))["success"]


async def test_running_appliance_is_changed_to_the_suggested_one(hass, entry, device, hass_ws_client):
    """The card gets the target only with a suggestion, and the sensors follow the change."""
    client = await hass_ws_client(hass)
    await teach(client, device, entry, "Vedenkeitin")
    await hass.async_block_till_done()
    book = entry.runtime_data.book
    (kettle,) = book.state()["appliances"]
    assert kettle["similar"] is None and kettle["swap"] is None
    assert not (await act(client, device, "swap", load_id=kettle["id"]))["success"]

    stove = Load((2000.0, 2000.0, 2000.0), name="Hella")
    book.learner.appliances.append(stove)
    book.add_sensors(stove)
    book.changed()
    await hass.async_block_till_done()
    kettle, other = book.state()["appliances"]
    assert (kettle["similar"], kettle["swap"], other["swap"]) == ("Hella", stove.id, None)
    assert (await act(client, device, "swap", load_id=kettle["id"], to=stove.id))["success"]
    await hass.async_block_till_done()
    assert float(hass.states.get(kettle["power"]).state) == 0
    assert float(hass.states.get(other["power"]).state) == 6000
    assert [a["swap"] for a in book.state()["appliances"]] == [None, kettle["id"]]


async def test_note_is_written_kept_edited_and_removed(hass, entry, device, hass_ws_client):
    """Free text about an appliance stays over a reload and goes away when emptied."""
    client = await hass_ws_client(hass)
    await teach(client, device, entry)
    await hass.async_block_till_done()
    load_id = entry.runtime_data.learner.appliances[0].id

    def note():
        return entry.runtime_data.book.state()["appliances"][0]["note"]

    assert note() is None
    text = "Kaksi vastusta\nja ohjausyksikkö"
    assert (await act(client, device, "note", load_id=load_id, note=f"  {text} \n"))["success"]
    assert note() == text
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert note() == text
    assert not (await act(client, device, "note", load_id=load_id, note="x" * 501))["success"]
    assert note() == text
    assert text not in str(await async_get_config_entry_diagnostics(hass, entry))
    assert (await act(client, device, "note", load_id=load_id, note="Uusi"))["success"]
    assert note() == "Uusi"
    assert (await act(client, device, "note", load_id=load_id, note="  "))["success"]
    assert note() is None
    assert not (await act(client, device, "note", load_id="nothing", note="x"))["success"]


async def test_note_moves_with_an_appliance_that_becomes_a_part(hass, entry, device, hass_ws_client):
    """Nothing that the user wrote is lost when two appliances become one."""
    client = await hass_ws_client(hass)
    await teach(client, device, entry)
    hass.states.async_set("switch.lamp", "off")
    assert (await act(client, device, "gather", name="Sauna", entities={"switch.lamp": 20}))["success"]
    stove, group = entry.runtime_data.learner.appliances
    assert (await act(client, device, "note", load_id=group.id, note="Saunan valot"))["success"]
    assert (await act(client, device, "note", load_id=stove.id, note="6 kW kiuas"))["success"]
    assert (await act(client, device, "join", load_id=stove.id, to=group.id))["success"]
    await hass.async_block_till_done()
    (row,) = entry.runtime_data.book.state()["appliances"]
    assert row["note"] == "Saunan valot\n6 kW kiuas"


@pytest.mark.parametrize(
    ("name", "icon"),
    [
        ("Keskuspölynimuri", "mdi:vacuum"),
        ("Central vacuum", "mdi:vacuum"),
        ("Robotti-imuri", "mdi:robot-vacuum"),
        ("Robot vacuum", "mdi:robot-vacuum"),
    ],
)
def test_vacuum_icons(name, icon):
    """A robot has its own picture, others get an ordinary vacuum cleaner."""
    assert icon_of(Load((0.0, 0.0, 0.0), name=name)) == icon


async def test_card_tells_the_energy_of_the_run_and_the_day(hass, entry, device, hass_ws_client, freezer):
    """The day begins at midnight of the home, and is not told before the first one after an update."""
    client = await hass_ws_client(hass)
    await teach(client, device, entry)
    await hass.async_block_till_done()
    book = entry.runtime_data.book
    load = book.learner.appliances[0]
    load.start(load.since)
    load.kwh, load.used = 3.0, [load.since, 1.234]

    def shown():
        row = book.state()["appliances"][0]
        return row["used"], row["today"]

    assert shown() == (1.23, 3.0)
    load.dawn = None  # stored by an older version
    assert shown() == (1.23, None)
    freezer.move_to(dt_util.start_of_local_day() + timedelta(days=1, seconds=5))
    book._keep()
    assert shown() == (1.23, 0.0)
    load.kwh += 0.5
    assert shown() == (1.23, 0.5)
    assert book._stored()["day"] == dt_util.now().date().isoformat()
