"""Sähkötaulu: one switchboard for any electricity meter."""

from __future__ import annotations

import asyncio
from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.const import CONF_HOST, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_track_utc_time_change
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from . import coming, contract_end, fmi, new_price, peaks, price_list, receipt, spot
from .appliances import ApplianceBook, async_forget_all, async_notify, async_register, can_learn
from .const import CONF_ROLE, CONF_SOURCE, DOMAIN, PRICE_NONE, ROLE_MAIN, SOURCE_COZIFY
from .coordinator import SahkotauluConfigEntry, SahkotauluCoordinator
from .fee_watch import FeeWatch
from .price import PriceCoordinator, price_source
from .sources import Source, SourceError
from .sources.cozify import CozifyHan
from .sources.entities import EntitySource

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
PLATFORMS = [Platform.BINARY_SENSOR, Platform.SENSOR]
PRICE_WAIT = 2  # seconds
CARDS_URL = "/sahkotaulu/sahkotaulu-cards.js"


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Offer the cards to every dashboard."""
    integration = await async_get_integration(hass, DOMAIN)
    path = Path(__file__).parent / "frontend" / "sahkotaulu-cards.js"
    await hass.http.async_register_static_paths([StaticPathConfig(CARDS_URL, str(path), True)])
    async_register(hass)
    receipt.async_register(hass)
    fmi.async_register(hass)
    peaks.async_register(hass)
    add_extra_js_url(hass, f"{CARDS_URL}?v={integration.version}")
    return True


async def async_setup_entry(hass: HomeAssistant, entry: SahkotauluConfigEntry) -> bool:
    """Start reading one meter."""
    coming.async_switch(hass, entry)
    source: Source
    if entry.data[CONF_SOURCE] == SOURCE_COZIFY:
        source = CozifyHan(async_get_clientsession(hass), entry.data[CONF_HOST])
        try:
            await source.async_read()  # a reader that is away is waited for only once
        except SourceError as err:
            raise ConfigEntryNotReady(str(err)) from err
        try:
            await source.async_identify()
        except SourceError:
            pass  # the name can wait, the readings come
    else:
        source = EntitySource(hass, entry.title, entry.data)
    coordinator = SahkotauluCoordinator(hass, entry, source)
    await price_list.async_load(hass, entry)
    if entry.data[CONF_ROLE] == ROLE_MAIN:
        coordinator.peaks = peaks.PeakBook(hass, entry, coordinator.hours)
        await coordinator.peaks.async_load()
        if coordinator.peaks.active:
            coordinator.fee = FeeWatch(entry.options, coordinator.hours, coordinator.peaks)
    await coordinator.async_config_entry_first_refresh()
    reader = source if isinstance(source, CozifyHan) else None
    if entry.data[CONF_ROLE] == ROLE_MAIN and price_source(entry.options, reader is not None) != PRICE_NONE:
        coordinator.prices = PriceCoordinator(hass, entry, reader)
        # Usually the price comes at once. A slow or missing one must not hold the meter or the start of Home Assistant
        fetch = entry.async_create_background_task(hass, coordinator.prices.async_refresh(), f"{DOMAIN} first price")
        await asyncio.wait([fetch], timeout=PRICE_WAIT)
        coordinator.prices.async_start()
    entry.runtime_data = coordinator
    if can_learn(entry):
        coordinator.book = ApplianceBook(hass, coordinator)
        await coordinator.book.async_start()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    async_notify(hass)
    if coordinator.peaks:
        coordinator.peaks.on_change = coordinator.async_recount
        coordinator.peaks.async_start()
    if coordinator.fee:
        entry.async_on_unload(async_track_utc_time_change(hass, coordinator.async_recount, minute=0, second=0))
    entry.async_create_background_task(hass, coordinator.async_listen(), f"{DOMAIN} live readings")
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    price_list.async_start(hass, entry)
    coming.async_start(hass, entry)
    contract_end.async_start(hass, entry)
    return True


async def _async_reload(hass: HomeAssistant, entry: SahkotauluConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: SahkotauluConfigEntry) -> bool:
    """Stop reading."""
    if entry.runtime_data.book:
        await entry.runtime_data.book.async_save()
    if entry.runtime_data.peaks:
        await entry.runtime_data.peaks.async_save()
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: SahkotauluConfigEntry) -> None:
    """Forget the appliances and the highest hours of a removed meter."""
    await async_forget_all(hass, entry.entry_id)
    await peaks.async_forget(hass, entry.entry_id)
    new_price.async_forget(hass, entry)
    contract_end.async_forget(hass, entry)
    await spot.async_forget(hass, entry.entry_id)
    await fmi.async_forget(hass)
    await price_list.async_forget(hass)
