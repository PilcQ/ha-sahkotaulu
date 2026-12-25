"""The integration inside Home Assistant."""

import json
from datetime import timedelta
from unittest.mock import patch

import pytest
from homeassistant import config_entries
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from custom_components.sahkotaulu.diagnostics import async_get_config_entry_diagnostics
from custom_components.sahkotaulu.sources.cozify import CozifyHan

from .conftest import HOST, METER, UUID

DOMAIN = "sahkotaulu"


def state(hass, key, platform="sensor", uid=UUID):
    """State of an entity by its key."""
    entity_id = er.async_get(hass).async_get_entity_id(platform, DOMAIN, f"{uid}_{key}")
    return hass.states.get(entity_id) if entity_id else None


async def setup(hass, entry):
    """Set up the entry."""
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_sensors(hass, reader, entry):
    await setup(hass, entry)
    assert float(state(hass, "power_import").state) == 9800
    assert float(state(hass, "power_export").state) == 0
    assert float(state(hass, "free_current").state) == pytest.approx(8.3)
    assert state(hass, "free_current").attributes["main_fuse"] == 25
    assert float(state(hass, "hour_forecast").state) == pytest.approx(9800)
    assert state(hass, "fuse_overload", "binary_sensor").state == "off"
    assert state(hass, "month_peak").state == "unknown"
    assert await hass.config_entries.async_unload(entry.entry_id)


async def test_unavailable_and_back(hass, reader, entry):
    await setup(hass, entry)
    reader.clear_requests()
    reader.get(f"http://{HOST}/meter", status=500)
    reader.get(f"http://{HOST}/sse", status=503)
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=40))
    await hass.async_block_till_done(wait_background_tasks=False)
    assert state(hass, "power_import").state == STATE_UNAVAILABLE


async def test_live_reading_updates(hass, reader, entry, freezer):
    async def listen(self, on_reading):
        for seconds in (0, 30, 61):
            freezer.move_to(start + timedelta(seconds=seconds))
            on_reading(self._accept(METER | {"ts": seconds + 1, "i": [30, 1, 1], "u": [260, 200, 230]}))

    start = dt_util.utcnow()
    with patch.object(CozifyHan, "async_listen", listen):
        await setup(hass, entry)
        await hass.async_block_till_done(wait_background_tasks=True)
    assert state(hass, "neutral_fault", "binary_sensor").state == "on"
    assert state(hass, "fuse_overload", "binary_sensor").state == "on"
    assert float(state(hass, "free_current").state) == -5


async def test_unreachable_retries(hass, aioclient_mock, entry):
    aioclient_mock.get(f"http://{HOST}/han", status=500)
    aioclient_mock.get(f"http://{HOST}/history/hourly", status=500)
    aioclient_mock.get(f"http://{HOST}/meter", status=500)
    assert not await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is config_entries.ConfigEntryState.SETUP_RETRY


async def test_add_by_address(hass, reader):
    r = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert r["type"] is FlowResultType.MENU
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"next_step_id": "cozify_han"})
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"host": f"http://{HOST}/ui"})
    assert r["type"] is FlowResultType.CREATE_ENTRY
    assert r["data"]["host"] == HOST and r["options"]["main_fuse"] == 35 and r["result"].unique_id == UUID
    await hass.async_block_till_done()


async def test_wrong_address(hass, aioclient_mock):
    aioclient_mock.get(f"http://{HOST}/han", status=404)
    r = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"next_step_id": "cozify_han"})
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"host": HOST})
    assert r["errors"] == {"base": "cannot_connect"}


def discovered(host):
    """Return a network announcement."""
    from ipaddress import ip_address

    return ZeroconfServiceInfo(
        ip_address=ip_address(host),
        ip_addresses=[ip_address(host)],
        port=80,
        hostname="x.local.",
        type="_cozify._tcp.local.",
        name="x._cozify._tcp.local.",
        properties={"model": "han"},
    )


async def test_discovery(hass, reader):
    r = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "zeroconf"}, data=discovered(HOST))
    assert r["step_id"] == "discovery_confirm"
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {})
    assert r["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()


async def test_discovery_follows_new_address(hass, reader, entry):
    hass.config_entries.async_update_entry(entry, data={**entry.data, "host": "192.0.2.99"})
    r = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "zeroconf"}, data=discovered(HOST))
    assert r["reason"] == "already_configured" and entry.data["host"] == HOST


async def test_reconfigure_keeps_entities(hass, reader, entry):
    await setup(hass, entry)
    before = {e.entity_id for e in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)}
    r = await entry.start_reconfigure_flow(hass)
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"host": HOST})
    assert r["reason"] == "reconfigure_successful"
    await hass.async_block_till_done()
    assert before == {e.entity_id for e in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)}


async def test_options_change_fuse(hass, reader, entry):
    await setup(hass, entry)
    r = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(r["flow_id"], {"main_fuse": 35, "hour_limit": 10})
    await hass.async_block_till_done()
    assert float(state(hass, "free_current").state) == pytest.approx(18.3)


async def test_other_meter(hass):
    kw = {"unit_of_measurement": "kW"}
    hass.states.async_set("sensor.p", "1.5", kw)
    r = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"next_step_id": "entities"})
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"name": "Keskus", "role": "main", "power": "sensor.p"})
    assert r["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    uid = r["result"].entry_id
    assert float(state(hass, "power_import", uid=uid).state) == 1500
    assert state(hass, "free_current", uid=uid) is None and state(hass, "voltage_l1", uid=uid) is None
    hass.states.async_set("sensor.p", "-0.4", kw)
    await hass.async_block_till_done()
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=1))
    await hass.async_block_till_done()
    assert float(state(hass, "power_export", uid=uid).state) == 400
    hass.states.async_set("sensor.p", "unavailable")
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=40))
    await hass.async_block_till_done()
    assert state(hass, "power_import", uid=uid).state == STATE_UNAVAILABLE


async def test_reader_price_and_extra(hass, reader, entry):
    hass.config_entries.async_update_entry(entry, options={**entry.options, "price_extra": 6.5})
    await setup(hass, entry)
    price = state(hass, "price")
    assert float(price.state) == pytest.approx(0.205) and price.attributes["unit_of_measurement"] == "EUR/kWh"


async def test_price_slot_changes_on_time(hass, reader, entry, freezer):
    freezer.move_to("2026-12-24 10:05:00+00:00")
    t = dt_util.utcnow().timestamp() - 300
    reader.clear_requests()
    base = f"http://{HOST}"
    for path, answer in {
        "han": {"uuid": UUID},
        "meter": METER,
        "history/hourly": {},
        "prices": {"price": 1, "currency": "EUR", "prices": [[t * 1000, 5], [(t + 900) * 1000, 9]]},
    }.items():
        reader.get(f"{base}/{path}", json=answer)
    reader.get(f"{base}/sse", status=503)
    await setup(hass, entry)
    assert float(state(hass, "price").state) == pytest.approx(0.05)
    assert len(state(hass, "price").attributes["slots"]) == 2
    freezer.move_to("2026-12-24 10:15:01.600+00:00")
    async_fire_time_changed(hass, dt_util.utcnow())
    await hass.async_block_till_done()
    assert float(state(hass, "price").state) == pytest.approx(0.09)


async def test_missing_price_does_not_stop_the_meter(hass, reader, entry):
    reader.clear_requests()
    reader.get(f"http://{HOST}/han", json={"uuid": UUID})
    reader.get(f"http://{HOST}/meter", json=METER)
    reader.get(f"http://{HOST}/history/hourly", status=503)
    reader.get(f"http://{HOST}/prices", status=503)
    reader.get(f"http://{HOST}/sse", status=503)
    await setup(hass, entry)
    assert float(state(hass, "power_import").state) == 9800
    assert state(hass, "price").state == STATE_UNAVAILABLE


async def test_price_from_a_sensor(hass, reader, entry):
    hass.states.async_set("sensor.price", "8.2", {"unit_of_measurement": "c/kWh"})
    hass.config_entries.async_update_entry(entry, options={**entry.options, "price_entity": "sensor.price"})
    await setup(hass, entry)
    assert float(state(hass, "price").state) == pytest.approx(0.082)
    hass.states.async_set("sensor.price", "-1", {"unit_of_measurement": "c/kWh"})
    await hass.async_block_till_done()
    assert float(state(hass, "price").state) == pytest.approx(-0.01)
    hass.states.async_set("sensor.price", "unavailable")
    await hass.async_block_till_done()
    assert state(hass, "price").state == STATE_UNAVAILABLE


async def test_solar(hass):
    hass.states.async_set("sensor.sun", "4200", {"unit_of_measurement": "W"})
    entry = MockConfigEntry(
        domain=DOMAIN, title="Aurinko", data={"source": "entities", "role": "production", "power": "sensor.sun"}
    )
    entry.add_to_hass(hass)
    await setup(hass, entry)
    assert float(state(hass, "power_production", uid=entry.entry_id).state) == 4200
    assert state(hass, "power_import", uid=entry.entry_id) is None


async def test_free_current_counts_known_production(hass, reader, entry):
    for n, watts in enumerate(("2300", "0", "0"), 1):
        hass.states.async_set(f"sensor.sun{n}", watts, {"unit_of_measurement": "W"})
    phases = {f"power_l{n}": f"sensor.sun{n}" for n in (1, 2, 3)}
    sun = MockConfigEntry(
        domain=DOMAIN, title="Aurinko", data={"source": "entities", "role": "production", "power": "sensor.sun1"} | phases
    )
    sun.add_to_hass(hass)
    await setup(hass, sun)
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert float(state(hass, "free_current_l1").state) == pytest.approx(25 - METER["i"][0] - 10)
    assert state(hass, "free_current").attributes["basis"] == "without_production"
    assert await hass.config_entries.async_unload(sun.entry_id)
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert state(hass, "free_current").attributes["basis"] == "production_hidden"


async def test_diagnostics_hide_the_home(hass, reader, entry):
    await setup(hass, entry)
    text = json.dumps(await async_get_config_entry_diagnostics(hass, entry))
    assert HOST not in text and UUID not in text and "Cozify-HAN-123" not in text


async def test_card_is_served(hass, reader, entry, hass_client_no_auth):
    await setup(hass, entry)
    response = await (await hass_client_no_auth()).get("/sahkotaulu/sahkotaulu-cards.js")
    assert response.status == 200 and "sahkotaulu-fit-card" in await response.text()


async def test_device_links_to_the_pages_of_the_reader(hass, reader, entry):
    await setup(hass, entry)
    (device,) = dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)
    assert device.configuration_url == f"http://{HOST}/ui"
