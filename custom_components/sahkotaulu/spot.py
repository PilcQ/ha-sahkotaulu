"""Spot price of Finland from the reader or a web service, with another one as a backup."""

from __future__ import annotations

import asyncio
import json
import logging
import math
import random
import time
from collections.abc import Mapping
from datetime import datetime, timedelta
from typing import Any

from aiohttp import ClientError
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    CONF_SOURCE,
    CONF_SPOT_BACKUP,
    CONF_SPOT_FIRST,
    DOMAIN,
    SOURCE_COZIFY,
    SPOT_HINTA,
    SPOT_PORSSISAHKO,
    SPOT_READER,
)
from .models import Prices
from .sources import SourceError
from .sources.cozify import CozifyHan, parse_reader
from .storage import WRONG_SHAPE

_LOGGER = logging.getLogger(__name__)

URLS = {
    SPOT_PORSSISAHKO: "https://api.porssisahko.net/v2/latest-prices.json",
    SPOT_HINTA: "https://api.spot-hinta.fi/TodayAndDayForward",
}
TIMEOUT = 20
FRESH = 120  # an answer is used again this long, because spot-hinta.fi allows one request a minute
RETRY = 900  # the wait for the prices of tomorrow, in seconds
PUBLISHED = 14 * 60  # minutes from midnight in Finland when the prices of tomorrow are usually out
LATE = 15 * 60  # the backup is asked for tomorrow from here on, if the first one does not have it
SPREAD = 10  # minutes, so that all homes do not ask at the same moment

type Slots = tuple[tuple[float, float], ...]


def reader_host(hass: HomeAssistant) -> str | None:
    """Address of a Cozify HAN that has been added, whichever meter the price is for."""
    entries = hass.config_entries.async_entries(DOMAIN, include_ignore=False, include_disabled=False)
    return next((entry.data[CONF_HOST] for entry in entries if entry.data.get(CONF_SOURCE) == SOURCE_COZIFY), None)


def spot_sources(hass: HomeAssistant) -> list[str]:
    """List where the spot price can be fetched here, the best first."""
    return [*([SPOT_READER] if reader_host(hass) else []), SPOT_PORSSISAHKO, SPOT_HINTA]


def chosen_sources(hass: HomeAssistant, options: Mapping[str, Any]) -> tuple[str, str]:
    """Return the first source and the backup. Those that are no longer here are replaced."""
    here = spot_sources(hass)
    first = options.get(CONF_SPOT_FIRST)
    first = first if first in here else here[0]
    backup = options.get(CONF_SPOT_BACKUP)
    if backup not in here or backup == first:
        backup = next(source for source in here if source != first)
    return first, backup


def _slot(start: Any, price: Any, factor: float) -> tuple[float, float]:
    if isinstance(price, bool) or not isinstance(price, int | float) or not math.isfinite(price):
        raise ValueError("Not a price")
    when = datetime.fromisoformat(start)
    if when.tzinfo is None:
        raise ValueError("A time without a zone")
    return when.timestamp(), price * factor


def parse_answer(source: str, raw: bytes) -> Slots:
    """Read the answer of a web service as (Unix start time, euros per kWh with VAT). Runs in a worker thread."""
    try:
        data = json.loads(raw)
        if source == SPOT_PORSSISAHKO:
            slots = [_slot(row["startDate"], row["price"], 0.01) for row in data["prices"]]
        else:
            slots = [_slot(row["DateTime"], row["PriceWithTax"], 1) for row in data]
    except (ValueError, TypeError, KeyError) as err:
        raise SourceError(f"{source}: not a price message") from err
    if not slots:
        raise SourceError(f"{source}: no prices")
    return tuple(sorted(slots))


def _store(hass: HomeAssistant, entry_id: str) -> Store[dict[str, Any]]:
    return Store(hass, 1, f"{DOMAIN}_spot_{entry_id}")


async def async_forget(hass: HomeAssistant, entry_id: str) -> None:
    """Remove the saved prices of a removed meter."""
    await _store(hass, entry_id).async_remove()


class SpotMarket:
    """Keeps the spot prices of today and tomorrow, and asks for more only when they are needed."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, reader: CozifyHan | None) -> None:
        """Remember the two sources."""
        self.first, self.backup = chosen_sources(hass, entry.options)
        self._hass = hass
        self._reader = reader
        self._slots: Slots = ()
        self._from: dict[float, str] = {}  # which source each slot came from
        self._asked = -math.inf
        self._store = _store(hass, entry.entry_id)
        self._loaded = False
        self._opens = PUBLISHED + random.uniform(0, SPREAD)
        # Shared by reloads of the entry
        self._answers: dict[str, tuple[float, Slots]] = hass.data.setdefault(f"{DOMAIN}_spot", {})

    @property
    def source(self) -> str:
        """Where the price of this moment came from."""
        now = time.time()
        start = next((start for start, _ in reversed(self._slots) if start <= now), None)
        return self.first if start is None else self._from[start]

    def _known(self, when: float) -> bool:
        return Prices("EUR", None, self._slots).at(when) is not None

    def _missing(self) -> bool:
        """Tell whether the price of now, or of tomorrow when it is due, is not known."""
        now = dt_util.now()
        if not self._known(now.timestamp()):
            return True
        # The day of the exchange ends at 1 in Finland, so noon tells whether tomorrow is known
        noon = dt_util.start_of_local_day(now + timedelta(days=1)) + timedelta(hours=12)
        return now.hour * 60 + now.minute >= self._opens and not self._known(noon.timestamp())

    def _add(self, source: str, slots: Slots, over: bool) -> None:
        """Join new slots to the known ones. Those of the first source replace the others."""
        new = dict.fromkeys((start for start, _ in slots), source)
        base, more, origin = (slots, self._slots, self._from) if over else (self._slots, slots, new)
        covered = Prices("EUR", None, base)
        extra = tuple(slot for slot in more if covered.at(slot[0]) is None)
        self._from = {**(new if over else self._from), **{start: origin[start] for start, _ in extra}}
        yesterday = dt_util.start_of_local_day().timestamp() - 86400
        self._slots = tuple(sorted(slot for slot in (*base, *extra) if slot[0] >= yesterday))
        self._from = {start: self._from[start] for start, _ in self._slots}

    async def _fetch(self, source: str) -> Slots:
        if source == SPOT_READER:
            host = reader_host(self._hass)
            reader = self._reader or (CozifyHan(async_get_clientsession(self._hass), host) if host else None)
            if reader is None:
                raise SourceError("No Cozify HAN")
            prices = parse_reader(await reader.async_prices())
            if prices.currency != "EUR" or not prices.slots:
                raise SourceError("The reader has no spot prices in euros")
            return prices.slots
        when, slots = self._answers.get(source, (-math.inf, ()))
        if time.monotonic() - when < FRESH:
            return slots
        try:
            async with asyncio.timeout(TIMEOUT):
                async with async_get_clientsession(self._hass).get(URLS[source]) as response:
                    if response.status != 200:
                        raise SourceError(f"{source}: HTTP {response.status}")
                    raw = await response.read()
        except (ClientError, TimeoutError) as err:
            raise SourceError(f"{source}: {type(err).__name__}") from None
        slots = await asyncio.to_thread(parse_answer, source, raw)
        self._answers[source] = (time.monotonic(), slots)
        return slots

    async def _load(self) -> None:
        """Bring back the prices that were known before a restart, so that an outage of the service does not show."""
        if self._loaded:
            return
        self._loaded = True
        try:
            saved = (await self._store.async_load() or {}).get("slots", [])
            rows = [(float(start), float(price), source) for start, price, source in saved]
        except WRONG_SHAPE:
            _LOGGER.debug("The saved spot prices cannot be read")
            return
        for source in (self.backup, self.first):  # those of a source that is no longer chosen are left out
            self._add(source, tuple((start, price) for start, price, by in rows if by == source), over=True)

    async def async_prices(self) -> Prices:
        """Return the known prices, after fetching what is missing."""
        await self._load()
        if self._missing() and (not self._known(time.time()) or time.monotonic() - self._asked >= RETRY):
            self._asked = time.monotonic()
            old = self._slots
            await self._ask()
            if self._slots != old:
                await self._store.async_save({"slots": [[*slot, self._from[slot[0]]] for slot in self._slots]})
        if not self._known(time.time()):
            raise SourceError("No spot price for this moment")
        return Prices("EUR", None, self._slots)

    async def _ask(self) -> None:
        """Ask the first source, and the backup if the first one fails or is late."""
        failed = False
        try:
            self._add(self.first, await self._fetch(self.first), over=True)
        except SourceError as err:
            failed = True
            _LOGGER.debug("Spot price: %s", err)
        now = dt_util.now()
        late = failed or not self._known(now.timestamp()) or now.hour * 60 + now.minute >= LATE
        if not self._missing() or not late:
            return
        try:
            self._add(self.backup, await self._fetch(self.backup), over=False)
        except SourceError as err:
            _LOGGER.debug("Spot price from the backup: %s", err)
