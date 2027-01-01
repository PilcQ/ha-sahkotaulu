"""Fetches the transfer prices once a day, so that a checked new price needs no new version of the integration.

The whole file is the same for everyone. GitHub sees the IP address of the home, but not its company or its use.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import date, datetime, timedelta
from typing import Any

from aiohttp import ClientError
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_call_later, async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import new_price
from .const import CONF_COMPANY, CONF_COMPARISON, CONF_TRANSFER_LISTED, CONF_TRANSFER_UPDATES, DOMAIN
from .transfer_tariffs import BUNDLED, PriceFile, merge, parse, price_list, prices_in_use, use

_LOGGER = logging.getLogger(__name__)
URL = "https://raw.githubusercontent.com/PilcQ/ha-sahkotaulu/main/custom_components/sahkotaulu/transfer_prices.json"
VERSION = 1
# Counted from the start of Home Assistant, so the homes do not ask at the same time. Less than a day, because a
# reload of the meter begins the count again
EVERY = timedelta(days=1)
FRESH = timedelta(hours=20)
RETRY = timedelta(hours=1)  # after a fetch that failed
TIMEOUT = 20
LARGEST = 1_000_000  # bytes


def _store(hass: HomeAssistant) -> Store[dict[str, Any]]:
    return Store(hass, VERSION, f"{DOMAIN}_transfer_prices")


def _follows(entry: ConfigEntry) -> bool:
    """Tell whether the meter uses the ready-made prices of a company."""
    other = entry.options.get(CONF_COMPARISON) or {}
    return bool(entry.options.get(CONF_TRANSFER_LISTED) or other.get(CONF_TRANSFER_LISTED))


async def async_forget(hass: HomeAssistant) -> None:
    """Remove the fetched prices when the last meter is removed."""
    if not hass.config_entries.async_entries(DOMAIN):
        await _store(hass).async_remove()
        hass.data.pop(f"{DOMAIN}_price_list", None)
        use(BUNDLED)


class PriceListUpdater:
    """The latest fetched prices, shared by all meters."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Start with the prices that came with the integration."""
        self._hass = hass
        self._store = _store(hass)
        self._lock = asyncio.Lock()
        self._loading = asyncio.Lock()  # apart from the fetch, so that no meter waits for the network when it starts
        self._loaded = False
        self._tag = ""
        self._next: datetime | None = None  # when to ask again
        self.failed = False  # whether the latest fetch failed

    async def async_load(self) -> None:
        """Bring back the prices that were fetched before a restart."""
        async with self._loading:
            if self._loaded:
                return
            self._loaded = True
            use(BUNDLED)
            if not (saved := await self._store.async_load()):
                return
            try:
                await self._take(saved["text"])
            except KeyError, TypeError, ValueError:
                _LOGGER.debug("The saved transfer prices cannot be read")
                return
            self._tag = str(saved.get("tag") or "")

    async def _take(self, text: str | bytes) -> None:
        def read(today: date) -> PriceFile:
            return merge(BUNDLED, parse(text, today))

        use(await self._hass.async_add_executor_job(read, dt_util.now().date()))

    async def async_fetch(self) -> None:
        """Ask for a newer file. Whatever goes wrong, the prices in use stay."""
        async with self._lock:
            now = dt_util.utcnow()
            if self._next and now < self._next:
                return
            self._next, self.failed = now + RETRY, True  # until the answer is known to be fine
            headers = {"If-None-Match": self._tag} if self._tag else {}
            try:
                async with asyncio.timeout(TIMEOUT):
                    async with async_get_clientsession(self._hass).get(URL, headers=headers) as response:
                        if response.status == 304:
                            self._next, self.failed = now + FRESH, False
                            return
                        if response.status != 200:
                            _LOGGER.debug("Transfer prices: HTTP %s", response.status)
                            return
                        raw = await response.read()
                        tag = response.headers.get("ETag", "")
                if len(raw) > LARGEST:
                    raise ValueError
                await self._take(raw)
                text = await self._hass.async_add_executor_job(raw.decode)
            except asyncio.CancelledError:
                self._next, self.failed = None, False  # a reload in the middle must not put the fetch off until tomorrow
                raise
            except (ClientError, TimeoutError, ValueError) as err:
                _LOGGER.debug("Transfer prices: %s", type(err).__name__)
                return
            # Only a file that could be read is remembered, so a broken one is asked for again
            self._next, self.failed = now + FRESH, False
            self._tag = tag
            await self._store.async_save({"tag": tag, "text": text})


async def async_load(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Take the latest known prices into use before the meter works out its own."""
    if _follows(entry) or new_price.watches(entry):
        await hass.data.setdefault(f"{DOMAIN}_price_list", PriceListUpdater(hass)).async_load()
        new_price.async_remember(hass, entry)


@callback
def async_start(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Keep the prices of a meter up to date, if the user allows it."""
    new_price.async_check(hass, entry)
    follows = _follows(entry)
    if not (follows or new_price.watches(entry)) or not entry.options.get(CONF_TRANSFER_UPDATES, True):
        return
    updater: PriceListUpdater = hass.data[f"{DOMAIN}_price_list"]
    company = entry.options.get(CONF_COMPANY) or ""

    def prices() -> tuple[Any, ...]:
        found = price_list(company)
        return (prices_in_use().tax, found and (found.products, found.power_products))

    used = prices()
    checked = (found := price_list(company)) and found.checked
    cancel_retry: CALLBACK_TYPE | None = None
    unloaded = False

    @callback
    def stop_retry() -> None:
        nonlocal cancel_retry
        if cancel_retry:
            cancel_retry()
            cancel_retry = None

    @callback
    def unload() -> None:
        nonlocal unloaded
        unloaded = True
        stop_retry()

    async def update(_now: datetime | None = None) -> None:
        nonlocal checked, cancel_retry
        stop_retry()
        await updater.async_fetch()
        if unloaded:
            return
        if updater.failed:
            stop_retry()
            cancel_retry = async_call_later(hass, RETRY, update)
        new_price.async_check(hass, entry)  # a change may also have waited for its first day
        if follows and prices() != used:
            hass.config_entries.async_schedule_reload(entry.entry_id)
        elif (found := price_list(company)) and found.checked != checked:
            checked = found.checked
            if entry.runtime_data.prices:
                entry.runtime_data.prices.async_update_listeners()

    entry.async_on_unload(unload)
    entry.async_on_unload(async_track_time_interval(hass, update, EVERY, cancel_on_shutdown=True))
    entry.async_create_background_task(hass, update(), f"{DOMAIN} transfer prices")
