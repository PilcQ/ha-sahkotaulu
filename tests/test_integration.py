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
from custom_components.sahkotaulu.sources.cozify import CozifyHan, parse_meter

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


async def test_without_a_stream_no_reading_is_missed(hass, reader, entry):
    """The reader gives its stream to a few programs only. Then the readings are asked for as often as they come."""
    await setup(hass, entry)
    coordinator = entry.runtime_data
    assert not coordinator.live
    assert coordinator.update_interval == timedelta(seconds=9)

    waits = []
    for _ in range(5):
        await coordinator.async_refresh()
        waits.append(coordinator.update_interval.total_seconds())
    assert waits == [2, 2, 2, 9, 9]  # a meter that is silent is not asked all the time

    reader.clear_requests()
    reader.get(f"http://{HOST}/meter", json={**METER, "ts": METER["ts"] + 10000})
    await coordinator.async_refresh()
    assert coordinator.update_interval == timedelta(seconds=9)

    coordinator._on_reading(parse_meter({**METER, "ts": METER["ts"] + 20000}))
    assert coordinator.live
    assert coordinator.update_interval == timedelta(seconds=30)

    reader.clear_requests()
    reader.get(f"http://{HOST}/meter", status=500)
    await coordinator.async_refresh()
    assert coordinator.update_interval == timedelta(seconds=9)
    await coordinator.async_refresh()
    assert coordinator.update_interval == timedelta(seconds=30)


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
    assert r["type"] is FlowResultType.MENU
    r = await hass.config_entries.options.async_configure(r["flow_id"], {"next_step_id": "limits"})
    await hass.config_entries.options.async_configure(r["flow_id"], {"main_fuse": 35, "hour_limit": 10})
    await hass.async_block_till_done()
    assert float(state(hass, "free_current").state) == pytest.approx(18.3)


async def test_home_details_reach_the_cards(hass, reader, entry):
    await setup(hass, entry)
    assert "heating" not in state(hass, "power_import").attributes
    await options(hass, entry, {"next_step_id": "home"}, {"heating": "ground_source", "extra_heat": "wood"})
    attributes = state(hass, "power_import").attributes
    assert attributes["heating"] == "ground_source"
    assert attributes["extra_heat"] == "wood"
    assert "floor_area" not in attributes
    answer = {"heating": "direct", "extra_heat": "none", "floor_area": 140, "water": "other"}
    answer |= {"climate_zone": "2", "renovation": "2026-06-15"}
    await options(hass, entry, {"next_step_id": "home"}, answer)
    attributes = state(hass, "power_import").attributes
    assert attributes["floor_area"] == 140 and attributes["water"] == "other"
    assert attributes["climate_zone"] == "2" and attributes["renovation"] == "2026-06-15"
    # The answers are there to correct, and an emptied area is forgotten
    r = await options(hass, entry, {"next_step_id": "home"})
    suggested = {str(k): (k.description or {}).get("suggested_value") for k in r["data_schema"].schema}
    assert suggested["heating"] == "direct" and suggested["floor_area"] == 140
    hass.config_entries.options.async_abort(r["flow_id"])
    await options(hass, entry, {"next_step_id": "home"}, {"heating": "direct", "extra_heat": "none"})
    attributes = state(hass, "power_import").attributes
    assert not {"floor_area", "climate_zone", "renovation"} & set(attributes)
    assert attributes["water"] == "heating"


async def add_other_meter(hass, role="main"):
    """Add a meter from sensors."""
    hass.config.country = "FI"
    hass.states.async_set("sensor.p", "1.5", {"unit_of_measurement": "kW"})
    flow = hass.config_entries.flow
    r = await flow.async_init(DOMAIN, context={"source": "user"})
    r = await flow.async_configure(r["flow_id"], {"next_step_id": "entities"})
    r = await flow.async_configure(r["flow_id"], {"name": "Keskus", "role": role, "power": "sensor.p"})
    return r if role != "main" else await flow.async_configure(r["flow_id"], {"main_fuse": 20})


async def test_first_time_asks_price_and_transfer(hass):
    r = await add_other_meter(hass)
    entry, options = r["result"], hass.config_entries.options
    kind, flow = r["next_flow"]
    assert kind == "options_flow" and options.async_get(flow)["step_id"] == "first"
    r = await options.async_configure(flow, {"next_step_id": "price"})
    source = next(key for key in r["data_schema"].schema if key == "price_source")
    assert not (source.description or {}).get("suggested_value")  # the user chooses
    await options.async_configure(flow, {"price_source": "fixed"})
    r = await options.async_configure(
        flow, {"price_month": "4", "price_fixed": "8", "price_fixed_margin": "0", "price_fixed_other": "0"}
    )
    assert r["step_id"] == "transfer" and entry.options["price_fixed"] == 8  # kept, also if the window is closed now
    await hass.async_block_till_done()
    await options.async_configure(flow, {"transfer_type": "general", "main_fuse": 20, "power_fee_enabled": False})
    prices = {"transfer_price": 4, "transfer_month": 10, "electricity_tax": 2.9}
    r = await options.async_configure(flow, prices)
    assert r["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert entry.options["transfer_price"] == 4 and entry.options["price_fixed"] == 8 and entry.options["main_fuse"] == 20
    assert float(state(hass, "price", uid=entry.entry_id).state) == pytest.approx(0.149)
    assert not entry.options.get("contract_history")


async def test_first_time_can_wait(hass):
    r = await add_other_meter(hass)
    before = dict(r["result"].options)
    done = await hass.config_entries.options.async_configure(r["next_flow"][1], {"next_step_id": "later"})
    assert done["type"] is FlowResultType.CREATE_ENTRY and dict(r["result"].options) == before
    await hass.async_block_till_done()


async def test_first_time_in_a_new_options_window(hass):
    r = await add_other_meter(hass)
    entry, options = r["result"], hass.config_entries.options
    opened = await options.async_init(entry.entry_id)
    assert opened["step_id"] == "first" and len(options.async_progress_by_handler(entry.entry_id)) == 1
    await options.async_configure(opened["flow_id"], {"next_step_id": "later"})
    assert (await options.async_init(entry.entry_id))["step_id"] == "init"
    await hass.async_block_till_done()


async def test_group_meter_asks_nothing_more(hass):
    r = await add_other_meter(hass, "production")
    assert r["type"] is FlowResultType.CREATE_ENTRY and "next_flow" not in r
    await hass.async_block_till_done()


async def test_reader_without_fuse_asks_it(hass, reader):
    with patch("custom_components.sahkotaulu.config_flow.CozifyHan.async_main_fuse", return_value=None):
        r = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "zeroconf"}, data=discovered(HOST))
        r = await hass.config_entries.flow.async_configure(r["flow_id"], {})
    assert r["step_id"] == "fuse"
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"main_fuse": 25})
    assert r["options"]["main_fuse"] == 25 and r["next_flow"][0] == "options_flow"
    await hass.async_block_till_done()


async def test_other_meter(hass):
    kw = {"unit_of_measurement": "kW"}
    hass.states.async_set("sensor.p", "1.5", kw)
    r = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"next_step_id": "entities"})
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"name": "Keskus", "role": "main", "power": "sensor.p"})
    assert r["step_id"] == "fuse"
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {})
    assert r["errors"] == {"main_fuse": "no_fuse"}
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"main_fuse": 20})
    assert r["type"] is FlowResultType.CREATE_ENTRY and r["options"]["main_fuse"] == 20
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


async def options(hass, entry, *steps):
    """Walk through the settings."""
    r = await hass.config_entries.options.async_init(entry.entry_id)
    for step in steps:
        r = await hass.config_entries.options.async_configure(r["flow_id"], step)
    if r.get("step_id") == "changed" and not r["errors"]:
        # These tests do not follow the contracts
        answer = {"change": "corrected", "day": "2026-01-01"}
        r = await hass.config_entries.options.async_configure(r["flow_id"], answer)
    await hass.async_block_till_done()
    return r


async def test_fixed_price_of_the_reader_beats_its_spot_prices(hass, reader, entry):
    """The reader sends spot prices also when its user has chosen a fixed price."""
    now = int(dt_util.utcnow().timestamp() // 900 * 900 * 1000)
    reader.clear_requests()
    base = f"http://{HOST}"
    for path, answer in {
        "han": {"uuid": UUID},
        "meter": METER,
        "history/hourly": {},
        "configuration": {"s": False, "p": 14},
        "prices": {"price": 14.0, "currency": "EUR", "prices": [[now, 2.4], [now + 900000, 2.9]]},
    }.items():
        reader.get(f"{base}/{path}", json=answer)
    reader.get(f"{base}/sse", status=503)
    await setup(hass, entry)
    assert float(state(hass, "price").state) == pytest.approx(0.14)
    assert state(hass, "price").attributes["slots"] == []


async def test_transfer_in_settings(hass, reader, entry, freezer):
    """The transfer has its own sensor, and the price is the whole one."""
    await hass.config.async_set_time_zone("Europe/Helsinki")
    freezer.move_to("2026-12-28 21:59:00+02:00")
    hass.config.country = "FI"
    await setup(hass, entry)
    assert state(hass, "transfer_price") is None
    r = await options(hass, entry, {"next_step_id": "transfer"}, {"transfer_type": "general", "main_fuse": 25})
    suggested = {str(k): (k.description or {}).get("suggested_value") for k in r["data_schema"].schema}
    assert suggested["electricity_tax"] == 2.92
    hass.config_entries.options.async_abort(r["flow_id"])
    night = {"transfer_type": "night", "transfer_company": " Oma Verkko Oy ", "main_fuse": 25}
    prices = {
        "transfer_price": 5.11,
        "transfer_price_low": 3.12,
        "transfer_month": 38.03,
        "electricity_tax": 2.92,
    }
    await options(hass, entry, {"next_step_id": "transfer"}, night, prices)
    move = state(hass, "transfer_price")
    assert float(move.state) == pytest.approx(0.0511)
    assert move.attributes["company"] == "Oma Verkko Oy"
    assert move.attributes["electricity_tax"] == pytest.approx(0.0292) and move.attributes["month_fee"] == 38.03
    price = state(hass, "price")
    assert float(price.state) == pytest.approx(0.14 + 0.0511 + 0.0292)
    # A fixed price has hours too, because the transfer changes
    hours = [round(p, 4) for _, p in price.attributes["slots"][:24]]
    assert hours == [0.2004] * 7 + [0.2203] * 15 + [0.2004] * 2
    freezer.move_to("2026-12-28 22:00:01.600+02:00")
    async_fire_time_changed(hass, dt_util.utcnow())
    await hass.async_block_till_done()
    assert float(state(hass, "transfer_price").state) == pytest.approx(0.0312)
    assert float(state(hass, "price").state) == pytest.approx(0.14 + 0.0312 + 0.0292)
    assert "Oma Verkko" not in str(await async_get_config_entry_diagnostics(hass, entry))
    del night["transfer_company"]
    await options(hass, entry, {"next_step_id": "transfer"}, night, prices)
    assert state(hass, "transfer_price").attributes["company"] == ""
    await options(hass, entry, {"next_step_id": "transfer"}, {"transfer_type": "none", "main_fuse": 25})
    assert float(state(hass, "price").state) == pytest.approx(0.14)


async def test_transfer_from_price_list(hass, reader, entry, freezer):
    """The prices of a known company are filled in, and they change on their first day."""
    await hass.config.async_set_time_zone("Europe/Helsinki")
    freezer.move_to("2026-12-31 12:00:00+02:00")
    hass.config.country, hass.config.language = "FI", "fi"
    await setup(hass, entry)
    choice = {"transfer_type": "night", "transfer_company": "Elenia Verkko Oyj", "main_fuse": 35}
    r = await options(hass, entry, {"next_step_id": "transfer"}, choice)
    assert r["type"] is FlowResultType.MENU and r["step_id"] == "transfer_found"
    assert r["description_placeholders"]["prices"].splitlines()[:2] == [
        "- 1.12.2026: 4,53 / 2,76 c/kWh, 66,11 €",
        "- 1.1.2027: 0,23 / 0,14 c/kWh, 3,30 €",
    ]
    hass.config_entries.options.async_abort(r["flow_id"])
    await options(hass, entry, {"next_step_id": "transfer"}, choice, {"next_step_id": "transfer_listed"})
    move = state(hass, "transfer_price")
    assert float(move.state) == pytest.approx(0.0453) and move.attributes["month_fee"] == 66.11
    assert move.attributes["electricity_tax"] == pytest.approx(0.0292)
    slots = [round(price, 4) for _, price in state(hass, "price").attributes["slots"]]
    assert slots[23:25] == [round(0.14 + 0.0276 + 0.0292, 4), round(0.14 + 0.0014 + 0.0292, 4)]
    general = choice | {"transfer_type": "general"}
    await options(hass, entry, {"next_step_id": "transfer"}, general, {"next_step_id": "transfer_listed"})
    slots = [round(price, 4) for _, price in state(hass, "price").attributes["slots"]]
    assert slots[23:25] == [round(0.14 + 0.0589 + 0.0292, 4), round(0.14 + 0.0029 + 0.0292, 4)]
    await options(hass, entry, {"next_step_id": "transfer"}, choice, {"next_step_id": "transfer_listed"})
    freezer.move_to("2027-01-01 00:00:01.600+02:00")
    async_fire_time_changed(hass, dt_util.utcnow())
    await hass.async_block_till_done()
    move = state(hass, "transfer_price")
    assert float(move.state) == pytest.approx(0.0014) and move.attributes["month_fee"] == 3.30
    # Own prices can be given also when the list is in use. They start from the prices of today.
    own = {"next_step_id": "transfer_own"}
    r = await options(hass, entry, {"next_step_id": "transfer"}, choice, own)
    suggested = {str(k): (k.description or {}).get("suggested_value") for k in r["data_schema"].schema}
    assert suggested["transfer_price"] == 0.23 and suggested["transfer_month"] == 3.30
    prices = {"transfer_price": 1, "transfer_price_low": 0.5, "transfer_month": 2, "electricity_tax": 2.92}
    r = await hass.config_entries.options.async_configure(r["flow_id"], prices)
    assert r["step_id"] == "changed"
    answer = {"change": "changed", "day": "2027-01-01"}
    await hass.config_entries.options.async_configure(r["flow_id"], answer)
    await hass.async_block_till_done()
    assert float(state(hass, "transfer_price").state) == pytest.approx(0.005)
    # They start from the list for another company, and are kept as they were for the same one
    choice["transfer_company"] = "Caruna Oy"
    r = await options(hass, entry, {"next_step_id": "transfer"}, choice, own)
    suggested = {str(k): (k.description or {}).get("suggested_value") for k in r["data_schema"].schema}
    assert suggested["transfer_price"] == 5.11 and suggested["transfer_month"] == 69.94
    hass.config_entries.options.async_abort(r["flow_id"])
    prices = {"transfer_price": 5, "transfer_price_low": 3, "transfer_month": 21.89, "electricity_tax": 2.92}
    await options(hass, entry, {"next_step_id": "transfer"}, choice, own, prices)
    assert state(hass, "transfer_price").attributes["month_fee"] == 21.89
    # The day of the typed prices moves when they are saved again, and the list has its own day
    assert state(hass, "transfer_price").attributes["price_checked"] == "2027-01-01"
    freezer.move_to("2027-01-02 12:00:00+02:00")
    await options(hass, entry, {"next_step_id": "transfer"}, choice, own, prices)
    move = state(hass, "transfer_price").attributes
    assert move["price_checked"] == "2027-01-02" and "price_list" not in move
    r = await options(hass, entry, {"next_step_id": "transfer"}, choice, own)
    suggested = {str(k): (k.description or {}).get("suggested_value") for k in r["data_schema"].schema}
    assert suggested["transfer_month"] == 21.89
    hass.config_entries.options.async_abort(r["flow_id"])
    # A company or a fuse that the list does not know goes straight to the prices
    for other in ({"transfer_company": "Oma Verkko Oy"}, {"main_fuse": 80}):
        r = await options(hass, entry, {"next_step_id": "transfer"}, choice | other)
        assert r["step_id"] == "transfer_night"
        hass.config_entries.options.async_abort(r["flow_id"])


async def test_lost_price_list(hass, reader, entry):
    """The prices of the day of the choice stay when the list no longer has the company."""
    saved = {"transfer_type": "general", "transfer_company": "Poistunut Oy", "transfer_listed": True}
    hass.config_entries.async_update_entry(entry, options=entry.options | saved | {"transfer_price": 4.5})
    await setup(hass, entry)
    assert float(state(hass, "transfer_price").state) == pytest.approx(0.045)


async def test_price_source_in_settings(hass, reader, entry):
    await setup(hass, entry)
    hass.config.country = "FI"
    source = {"price_source": "fixed", "price_seller": " Oma Sähkö Oy "}
    await options(hass, entry, {"next_step_id": "price"}, source, {"price_month": "3,5", "price_fixed": "8,5"})
    assert state(hass, "price").attributes["company"] == "Oma Sähkö Oy"
    assert state(hass, "price").attributes["month_fee"] == 3.5
    assert "Oma Sähkö" not in str(await async_get_config_entry_diagnostics(hass, entry))
    assert float(state(hass, "price").state) == pytest.approx(0.085)
    hass.states.async_set("sensor.price", "3", {"unit_of_measurement": "c/kWh"})
    sensor = {"price_entity": "sensor.price", "price_extra": 0.5}
    await options(hass, entry, {"next_step_id": "price"}, {"price_source": "sensor"}, sensor)
    assert state(hass, "price").attributes["company"] == ""
    assert float(state(hass, "price").state) == pytest.approx(0.035)
    await options(hass, entry, {"next_step_id": "price"}, {"price_source": "cozify"}, {"price_extra": 0})
    assert float(state(hass, "price").state) == pytest.approx(0.14)
    assert entry.options["main_fuse"] == 25


async def test_price_slot_changes_on_time(hass, reader, entry, freezer):
    freezer.move_to("2026-12-24 10:05:00+00:00")
    t = dt_util.utcnow().timestamp() - 300
    reader.clear_requests()
    base = f"http://{HOST}"
    for path, answer in {
        "han": {"uuid": UUID},
        "meter": METER,
        "history/hourly": {},
        "configuration": {"s": True},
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


async def test_fixed_price_page_has_all_the_figures_typed_with_a_comma_or_a_point(hass, reader, entry):
    """The monthly fee and the parts are on one page, and a phone can type them."""
    await setup(hass, entry)
    r = await options(hass, entry, {"next_step_id": "price"}, {"price_source": "fixed"})
    assert r["step_id"] == "price_fixed"
    assert [str(k) for k in r["data_schema"].schema][:4] == [
        "price_month",
        "price_fixed",
        "price_fixed_margin",
        "price_fixed_other",
    ]
    flow = r["flow_id"]
    page = {"price_month": "5,99", "price_fixed": "9,89", "price_fixed_margin": "", "price_fixed_other": "0.3"}
    r = await hass.config_entries.options.async_configure(flow, {**page, "price_fixed": "abc", "price_month": "-1"})
    assert r["errors"] == {"price_fixed": "not_a_number", "price_month": "out_of_range"}
    r = await hass.config_entries.options.async_configure(flow, page)
    assert r["type"] == "create_entry"
    assert entry.options["price_month"] == 5.99 and entry.options["price_fixed"] == 9.89
    assert entry.options["price_fixed_margin"] == 0 and entry.options["price_fixed_other"] == 0.3
    await hass.async_block_till_done()
    assert state(hass, "price").attributes["month_fee"] == 5.99


async def test_fixed_price_in_parts_and_the_next_one(hass, reader, entry, freezer):
    """An old single price stays, the parts are added up and a next price from older settings begins by itself."""
    await hass.config.async_set_time_zone("Europe/Helsinki")
    freezer.move_to("2026-12-30 23:58:00+02:00")
    old = {**entry.options, "price_source": "fixed", "price_fixed": 9.0, "price_extra": 5}
    hass.config_entries.async_update_entry(entry, options=old)
    await setup(hass, entry)
    assert float(state(hass, "price").state) == pytest.approx(0.09)
    assert state(hass, "price").attributes["next_price"] is None
    steps = ({"next_step_id": "price"}, {"price_source": "fixed"})
    parts = {"price_fixed": "9", "price_fixed_margin": "1.5", "price_fixed_other": "0.05"}
    r = await options(hass, entry, *steps)
    assert "price_fixed_next" not in r["data_schema"].schema  # a new one is given as a coming contract
    hass.config_entries.options.async_abort(r["flow_id"])
    waiting = {**entry.options, "price_fixed_next": 10.0, "price_fixed_from": "2026-12-31"}
    hass.config_entries.async_update_entry(entry, options=waiting)
    await hass.async_block_till_done()
    r = await options(hass, entry, *steps, {**parts, "price_fixed_next": "11"})
    assert r["errors"] == {"base": "next_price"}
    hass.config_entries.options.async_abort(r["flow_id"])
    await options(hass, entry, *steps, {**parts, "price_fixed_next": "11", "price_fixed_from": "2026-12-31"})
    price = state(hass, "price")
    assert float(price.state) == pytest.approx(0.1055)
    begins = dt_util.parse_datetime("2026-12-31T00:00:00+02:00").timestamp() * 1000
    assert price.attributes["next_price"] == {"from": begins, "price": pytest.approx(0.1255)}
    assert [round(p, 4) for _, p in price.attributes["slots"]] == [0.1055] * 24 + [0.1255] * 24
    freezer.move_to("2026-12-31 00:00:01.600+02:00")
    async_fire_time_changed(hass, dt_util.utcnow())
    await hass.async_block_till_done()
    price = state(hass, "price")
    assert float(price.state) == pytest.approx(0.1255) and price.attributes["next_price"] is None
    # The settings show the new price as the present one
    r = await options(hass, entry, *steps)
    shown = {str(k): (k.description or {}).get("suggested_value") for k in r["data_schema"].schema}
    assert shown["price_fixed"] == "11" and "price_fixed_next" not in shown and shown["price_fixed_margin"] == "1.5"
    hass.config_entries.options.async_abort(r["flow_id"])
    await options(hass, entry, *steps, {**parts, "price_fixed": "11"})
    assert entry.options["price_fixed_next"] is None and float(state(hass, "price").state) == pytest.approx(0.1255)


async def test_fault_service_number(hass, reader, entry):
    """The number is empty until the user picks a company or types a number, and never that of another company."""
    hass.config.country = "FI"
    await setup(hass, entry)

    def suggested(r):
        return {str(k): (k.description or {}).get("suggested_value") for k in r["data_schema"].schema}

    def shown():
        a = state(hass, "neutral_fault", "binary_sensor").attributes
        return a["grid_company"], a["fault_service_number"]

    async def pick(company):
        await options(hass, entry, {"next_step_id": "transfer"}, {"transfer_type": "none", "main_fuse": 25} | company)
        await hass.async_block_till_done()

    async def give(**number):
        r = await options(hass, entry, {"next_step_id": "fault_service"}, number)
        await hass.async_block_till_done()
        return r

    assert shown() == (None, None)
    r = await options(hass, entry, {"next_step_id": "fault_service"})
    assert r["step_id"] == "fault_service" and suggested(r)["fault_phone"] == ""
    hass.config_entries.options.async_abort(r["flow_id"])

    # A known company brings its number, and saving it as it is keeps following the list
    await pick({"transfer_company": "Elenia Verkko Oyj"})
    assert shown() == ("Elenia Verkko Oyj", "0800 100 100")
    r = await options(hass, entry, {"next_step_id": "fault_service"})
    assert r["step_id"] == "fault_service_listed" and suggested(r)["fault_phone"] == "0800 100 100"
    hass.config_entries.options.async_abort(r["flow_id"])
    await give(fault_phone="0800100100")
    assert entry.options["fault_phone"] is None

    # Another number can always be typed, also none, but not a word
    r = await give(fault_phone="soita")
    assert r["errors"] == {"fault_phone": "phone"}
    hass.config_entries.options.async_abort(r["flow_id"])
    await give(fault_phone=" 0800 000 000 ")
    assert shown() == ("Elenia Verkko Oyj", "0800 000 000")
    diagnostics = await async_get_config_entry_diagnostics(hass, entry)
    assert "0800" not in str(diagnostics) and "Elenia" not in str(diagnostics)
    await give()
    assert shown() == ("Elenia Verkko Oyj", None)

    # A typed number does not follow to another company
    await give(fault_phone="0800 000 000")
    await pick({"transfer_company": "Muu Oy"})
    assert shown() == ("Muu Oy", None)
    await give(fault_phone="0800 000 000")
    await pick({"transfer_company": "Muu Oy"})
    assert shown() == ("Muu Oy", "0800 000 000")
    await pick({})
    assert shown() == (None, None)
