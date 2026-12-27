"""Suggesting a power meter that measures the same run as the meter of the home."""

import time

import pytest
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from custom_components.sahkotaulu.learn import Learner, Load
from custom_components.sahkotaulu.meters import MeterWatch

from .test_appliances import act, device  # noqa: F401

START = 1_798_000_000.0
PLUG = "sensor.plug"


def follow(watch, power, seconds=3000, home=lambda t, watts: (watts + 400, 300.0, 300.0), entity=PLUG):
    """Give readings every ten seconds. Power is a function of the seconds."""
    for t in range(0, seconds, 10):
        watts = power(t)
        phases = home(t, watts or 0.0)
        watch.add(START + t, {entity: watts}, (*phases, sum(phases)))


def heats(start, end, watts=2100.0, idle=60.0):
    return lambda t: watts if start <= t < end else idle


def compare(watch, runs, watts=1980.0, now=2800):
    watch.check(START + now, [("oven", watts, [[START + a, b] for a, b in runs])])
    return watch.best({"oven": watts})


def test_meter_that_tells_of_the_same_run():
    watch = MeterWatch()
    follow(watch, heats(1010, 1990))
    match = compare(watch, [(1030, 950)], now=2800)
    assert (match.entity, match.load) == (PLUG, "oven")
    assert match.metered_start == START + 1010
    assert match.metered_length == 980
    assert match.watts == pytest.approx(2100)


@pytest.mark.parametrize(
    "power",
    [
        heats(1100, 2000),  # starts later
        heats(1000, 1900),  # ends earlier
        heats(1000, 2600),  # goes on
        heats(1000, 2000, watts=1500),  # another power
        heats(1000, 2000, idle=900),  # a whole floor
        lambda t: 2100.0 if 1000 <= t < 2000 and t % 120 < 60 else 60.0,  # a thermostat
        lambda t: None if t == 1500 else heats(1000, 2000)(t),  # a gap
    ],
)
def test_meter_of_something_else(power):
    fine = MeterWatch()
    follow(fine, heats(1000, 2000))
    assert compare(fine, [(1000, 1000)], now=2800)
    watch = MeterWatch()
    follow(watch, power)
    assert compare(watch, [(1000, 1000)], now=2800) is None


def test_another_meter_of_the_whole_home_or_a_phase_is_not_an_appliance():
    """A sensor that repeats a phase tells of every run."""
    watch = MeterWatch()
    follow(watch, heats(1000, 2000, idle=110.0), home=lambda t, watts: (watts + 5, 300.0, 300.0))
    assert compare(watch, [(1000, 1000)], now=2800) is None


def test_short_runs_need_another_like_them():
    watch = MeterWatch()
    runs = [(500, 120), (1500, 130)]
    follow(watch, lambda t: 2000.0 if any(a <= t < a + b for a, b in runs) else 0.0)
    assert compare(watch, runs[:1], now=800) is None
    assert compare(watch, runs, now=1800) is not None


def test_answer_covers_other_sensors_of_the_same_run():
    """A template that copies the plug is not offered after the plug. Another load may still be."""
    watch = MeterWatch()
    power = heats(1000, 2000)
    for t in range(0, 3000, 10):
        watch.add(START + t, {PLUG: power(t), "sensor.copy": power(t)}, (500.0, 300.0, 300.0, 1100.0))
    assert compare(watch, [(1000, 1000)], now=2800)
    watch.settle(PLUG, "oven", same=False)
    assert watch.best({"oven": 1980.0}) is None
    assert ("sensor.copy", "oven") in watch.refused
    again = MeterWatch()
    again.restore(watch.as_dict())
    assert again.refused == watch.refused


def test_measured_appliance_is_no_longer_recognised():
    """The appliance keeps its id and energy, and its own meter tells the power."""
    learner = Learner()
    learner.read = lambda part: 1900.0
    washer = Load((0.0, 1980.0, 0.0), name="Pesukone", kwh=3.0, since=START)
    learner.appliances = [washer]
    learner.measure(washer, PLUG)
    assert (washer.power, washer.kwh, washer.leaves, washer.estimated) == (1900.0, 3.0, [], False)
    # A part of a group keeps its place and name
    plates = [Load((2000.0, 0.0, 0.0), name="Iso"), Load((0.0, 1000.0, 0.0), name="Pieni")]
    group = Load((0.0, 0.0, 0.0), name="Keittiö", parts=plates)
    learner.appliances.append(group)
    learner.measure(plates[0], "sensor.other")
    assert [(part.name, part.entity) for part in group.parts] == [("Iso", "sensor.other"), ("Pieni", None)]


@pytest.fixture
def offered(hass, entry, device):  # noqa: F811
    """An oven whose latest run was a dishwasher that has a plug."""
    plug = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={("test", "plug")}, manufacturer="Maker", name="Maker tiskikone"
    )
    item = er.async_get(hass).async_get_or_create("sensor", "test", "plug", device_id=plug.id, suggested_object_id="plug")
    hass.states.async_set(item.entity_id, "60", {"unit_of_measurement": "W", "device_class": "power"})
    book, now = entry.runtime_data.book, time.time()
    oven = Load((1980.0, 0.0, 0.0), name="Uuni", runs=[[now - 900, 700.0]])
    book.learner.appliances.append(oven)
    book._looked = 0.0
    book._compare_meters()
    for ago, power in ((2000, 60.0), (905, 2100.0), (200, 60.0)):
        book.meters._seen[item.entity_id].append((now - ago, power))
    book.meters._seen[item.entity_id].popleft()
    book.meters._judged.clear()
    book._compare_meters()
    return book, oven, item.entity_id


async def test_offer_makes_a_new_appliance(hass, device, hass_ws_client, offered):  # noqa: F811
    book, oven, plug = offered
    client = await hass_ws_client(hass)
    offer = book.state()["meter"]
    assert (offer["entity"], offer["name"], offer["known"], offer["same"]) == (plug, "Tiskikone", "Uuni", False)
    assert offer["icon"] == "mdi:dishwasher"
    assert "meters" in book._stored()
    assert not (await act(client, device, "link", load_id=oven.id, to="sensor.other"))["success"]
    assert (await act(client, device, "link", load_id=oven.id, to=plug))["success"]
    await hass.async_block_till_done()
    state = book.state()
    assert state["meter"] is None
    assert [row["name"] for row in state["appliances"]] == ["Uuni", "Tiskikone"]
    assert float(hass.states.get(state["appliances"][1]["power"]).state) == 60


async def test_offer_is_the_meter_of_the_appliance_itself(hass, device, hass_ws_client, offered):  # noqa: F811
    book, oven, plug = offered
    oven.name = "Tiskikone"
    assert book.state()["meter"]["same"]
    client = await hass_ws_client(hass)
    assert (await act(client, device, "link_same", load_id=oven.id, to=plug))["success"]
    (row,) = book.state()["appliances"]
    assert (row["id"], row["now"], row["estimated"]) == (oven.id, 60, False)
    assert book.state()["meter"] is None


async def test_offer_is_refused_for_good(hass, device, hass_ws_client, offered):  # noqa: F811
    book, oven, plug = offered
    client = await hass_ws_client(hass)
    assert (await act(client, device, "not_same", load_id=oven.id, to=plug))["success"]
    book.meters._judged.clear()
    book._compare_meters()
    assert book.state()["meter"] is None
    assert len(book.state()["appliances"]) == 1


async def test_unknown_load_becomes_the_measured_appliance(hass, device, hass_ws_client, offered):  # noqa: F811
    book, oven, plug = offered
    book.learner.appliances.remove(oven)
    oven.name = None
    book.learner.findings.append(oven)
    client = await hass_ws_client(hass)
    assert book.state()["meter"]["known"] is None
    assert not (await act(client, device, "link_same", load_id=oven.id, to=plug))["success"]
    assert (await act(client, device, "link", load_id=oven.id, to=plug))["success"]
    assert book.learner.findings == []
