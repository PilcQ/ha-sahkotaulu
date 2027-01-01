"""Nothing that is slow, silent or broken may stop the meter."""

import asyncio
from datetime import timedelta

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_fire_time_changed

import custom_components.sahkotaulu as integration
from custom_components.sahkotaulu import coordinator as coordinators
from custom_components.sahkotaulu import price_list, spot
from custom_components.sahkotaulu.hour import HourTracker
from custom_components.sahkotaulu.sources import cozify

from .conftest import HOST, METER, UUID
from .test_price_list import LISTED

NOW = 1_800_000_000.0 - 1_800_000_000 % 3600


def never(asked):
    """Return an answer that does not come."""

    async def answer(method, url, data):
        asked.append(str(url))
        await asyncio.Event().wait()

    return answer


def options(hass, entry, **more):
    hass.config_entries.async_update_entry(entry, options={**entry.options, **more})


async def test_silent_price_services_do_not_hold_the_meter(hass, reader, entry, monkeypatch):
    monkeypatch.setattr(integration, "PRICE_WAIT", 0.05)
    monkeypatch.setattr(spot, "TIMEOUT", 0.5)
    asked = []
    for url in spot.URLS.values():
        reader.get(url, side_effect=never(asked))
    options(hass, entry, price_source="spot", spot_first="porssisahko", spot_backup="spot_hinta")
    began = hass.loop.time()
    assert await hass.config_entries.async_setup(entry.entry_id)
    assert hass.loop.time() - began < 0.45  # the first service alone would take longer
    assert len(asked) == 1 and entry.state is ConfigEntryState.LOADED
    find = er.async_get(hass).async_get_entity_id
    assert hass.states.get(find("sensor", "sahkotaulu", f"{UUID}_power_import")).state not in ("unavailable", "unknown")
    price = find("sensor", "sahkotaulu", f"{UUID}_price")
    assert hass.states.get(price).state == "unavailable"

    # The price that comes later is shown
    now = dt_util.utcnow().timestamp()
    entry.runtime_data.prices.spot._add(spot.SPOT_HINTA, ((now - 60, 0.1),), over=True)
    await entry.runtime_data.prices.async_refresh()
    assert float(hass.states.get(price).state) == pytest.approx(0.1)
    assert await hass.config_entries.async_unload(entry.entry_id)


async def test_silent_reader_is_waited_for_once(hass, aioclient_mock, entry, monkeypatch):
    monkeypatch.setattr(cozify, "TIMEOUT", 0.05)
    asked = []
    for path in ("han", "history/hourly", "meter"):
        aioclient_mock.get(f"http://{HOST}/{path}", side_effect=never(asked))
    assert not await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_RETRY
    assert asked == [f"http://{HOST}/meter"]


async def test_live_readings_start_again_after_any_error(hass, reader, entry, monkeypatch, caplog):
    opened = []

    async def listen(self, on_reading):
        opened.append(1)
        if len(opened) == 1:
            raise RuntimeError("odd")
        on_reading(cozify.parse_meter({**METER, "ts": METER["ts"] + 10000}))
        await asyncio.Event().wait()

    monkeypatch.setattr(coordinators, "LISTEN_AGAIN", 0)
    monkeypatch.setattr(cozify.CozifyHan, "async_listen", listen)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await asyncio.sleep(0.01)
    assert len(opened) == 2 and entry.runtime_data.live
    assert "The live readings stopped" in caplog.text
    assert await hass.config_entries.async_unload(entry.entry_id)


@pytest.mark.parametrize("name", ["sahkotaulu_power_fee_{}", "sahkotaulu.{}"])
async def test_unreadable_storage_is_set_aside(hass, reader, hass_storage, entry, caplog, name):
    key = name.format(entry.entry_id)
    data = {"appliances": [{"odd": 1}], "hours": [["odd"]]}
    hass_storage[key] = {"version": 1, "minor_version": 1, "key": key, "data": data}
    sensor = er.async_get(hass).async_get_or_create(
        "sensor", "sahkotaulu", f"{UUID}_appliance_abc_power", config_entry=entry, translation_key="appliance_power"
    )
    assert await hass.config_entries.async_setup(entry.entry_id)
    assert hass_storage[f"{key}.unreadable"]["data"] == data
    assert f"{key}.unreadable" in caplog.text
    # The sensors of the appliances wait for the data to be repaired
    assert (er.async_get(hass).async_get(sensor.entity_id) is not None) is (name == "sahkotaulu.{}")
    await hass.config_entries.async_remove(entry.entry_id)
    assert f"{key}.unreadable" not in hass_storage


async def test_failed_price_list_is_asked_for_again_in_an_hour(hass, reader, entry, freezer):
    def asked():
        return sum(str(call[1]) == price_list.URL for call in reader.mock_calls)

    async def later(**time):
        freezer.tick(timedelta(**time))
        async_fire_time_changed(hass)
        await hass.async_block_till_done(wait_background_tasks=False)

    options(hass, entry, **LISTED)
    assert await hass.config_entries.async_setup(entry.entry_id)  # the service answers 404
    await hass.async_block_till_done()
    assert asked() == 1
    await later(minutes=50)
    assert asked() == 1
    await later(minutes=11)
    assert asked() == 2
    assert await hass.config_entries.async_unload(entry.entry_id)
    await later(hours=2)
    assert asked() == 2


async def test_start_does_not_wait_for_the_fetch_of_another_meter(hass, aioclient_mock):
    updater = price_list.PriceListUpdater(hass)
    await updater.async_load()
    aioclient_mock.get(price_list.URL, side_effect=never([]))
    fetch = hass.async_create_background_task(updater.async_fetch(), "fetch")
    await asyncio.sleep(0)
    async with asyncio.timeout(0.5):
        await updater.async_load()
    assert not fetch.done()
    fetch.cancel()


def test_hour_goes_on_after_the_clock_is_moved_back():
    hours = HourTracker()
    hours.add(NOW + 7200, 1000)
    hours.add(NOW + 7210, 1000)
    hours.add(NOW + 7205, 9000)  # two readings in the wrong order change nothing
    assert hours.last_power == 1000
    for second in range(0, 3610, 10):
        hours.add(NOW + second, 5000)
    assert hours.pop_finished() == [(int(NOW), pytest.approx(5000))]
