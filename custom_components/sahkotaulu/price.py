"""Price of electricity, in whole currency units per kilowatt-hour."""

from __future__ import annotations

import logging
import math
import time
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_change
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import CONF_PRICE_ENTITY, CONF_PRICE_EXTRA, DOMAIN
from .sources import SourceError
from .sources.cozify import CozifyHan

_LOGGER = logging.getLogger(__name__)
HOUR = 3600
FETCH = timedelta(minutes=30)
CURRENCIES = {"€": "EUR", "kr": "SEK", "£": "GBP"}
MINOR = {"c": "EUR", "snt": "EUR", "cent": "EUR", "cents": "EUR", "öre": "SEK", "øre": "NOK"}
PER = {"kwh": 1.0, "mwh": 0.001, "wh": 1000.0}


@dataclass(frozen=True, slots=True)
class Prices:
    """The price now and the known price slots (Unix start time, price), oldest first."""

    currency: str
    current: float | None
    slots: tuple[tuple[float, float], ...] = ()

    def at(self, when: float) -> float | None:
        """Price at a moment. Without slots the price is a fixed one."""
        if not self.slots:
            return self.current
        for index in range(len(self.slots) - 1, -1, -1):
            start, price = self.slots[index]
            if start <= when:
                last = index == len(self.slots) - 1
                # The last slot lasts as long as the one before it
                length = self.slots[index][0] - self.slots[index - 1][0] if last and index else HOUR
                end = start + min(length, HOUR) if last else min(self.slots[index + 1][0], start + HOUR)
                return price if when < end else None
        return None


def _finite(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        number = float(value)
    except TypeError, ValueError:
        return None
    return number if math.isfinite(number) else None


def parse_reader(data: Any) -> Prices:
    """Read the price message of a Cozify HAN. It is in cents or another minor unit."""
    if not isinstance(data, dict) or not isinstance(data.get("currency"), str):
        raise SourceError("Not a price message")
    current = _finite(data.get("price"))
    slots = []
    for item in data.get("prices") or []:
        if isinstance(item, list) and len(item) == 2:
            start, price = _finite(item[0]), _finite(item[1])
            if start is not None and price is not None:
                slots.append((start / 1000, price / 100))
    return Prices(data["currency"], None if current is None else current / 100, tuple(sorted(slots)))


def unit_factor(unit: str | None) -> tuple[str, float] | None:
    """Turn a unit such as c/kWh or EUR/MWh into (currency, factor)."""
    money, _, energy = (unit or "").partition("/")
    money, per = money.strip(), PER.get(energy.strip().lower())
    if per is None or not money:
        return None
    if money.lower() in MINOR:
        return MINOR[money.lower()], per / 100
    currency = CURRENCIES.get(money, money.upper())
    return (currency, per) if len(currency) == 3 and currency.isalpha() else None


def _start(value: Any) -> float | None:
    when = value if isinstance(value, datetime) else dt_util.parse_datetime(str(value))
    return None if when is None else dt_util.as_utc(when).timestamp()


def parse_state(value: str, attributes: Mapping[str, Any]) -> Prices | None:
    """Read a price sensor, with the slots that Nord Pool style sensors carry."""
    unit = unit_factor(attributes.get(ATTR_UNIT_OF_MEASUREMENT))
    if unit is None:
        return None
    currency, factor = unit
    current = _finite(value)
    slots = []
    for key in ("raw_today", "raw_tomorrow"):
        rows = attributes.get(key)
        for row in rows if isinstance(rows, list | tuple) else []:
            if isinstance(row, Mapping):
                start, price = _start(row.get("start")), _finite(row.get("value"))
                if start is not None and price is not None:
                    slots.append((start, price * factor))
    return Prices(currency, None if current is None else current * factor, tuple(sorted(slots)))


class PriceCoordinator(DataUpdateCoordinator[Prices]):
    """Keeps the prices. The extra covers transfer, tax and margin."""

    def __init__(self, hass: HomeAssistant, entry: Any, reader: CozifyHan | None) -> None:
        """Choose between a price sensor and the reader."""
        self.entity_id: str | None = entry.options.get(CONF_PRICE_ENTITY)
        self.extra = float(entry.options.get(CONF_PRICE_EXTRA, 0)) / 100
        self._reader = reader
        interval = None if self.entity_id else FETCH
        super().__init__(hass, _LOGGER, config_entry=entry, name=f"{DOMAIN} price", update_interval=interval)

    async def _async_update_data(self) -> Prices:
        if self.entity_id:
            return self._from_entity()
        try:
            assert self._reader is not None
            return parse_reader(await self._reader.async_prices())
        except SourceError as err:
            raise UpdateFailed(str(err)) from err

    def _from_entity(self) -> Prices:
        state = self.hass.states.get(self.entity_id or "")
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            raise UpdateFailed("The price sensor has no value")
        prices = parse_state(state.state, state.attributes)
        if prices is None:
            raise UpdateFailed("The unit of the price sensor is not a price of energy")
        return prices

    @callback
    def async_start(self) -> None:
        """Follow the sensor and step to the next slot on time."""
        assert self.config_entry is not None

        @callback
        def next_slot(_now: datetime) -> None:
            self.async_update_listeners()

        @callback
        def changed(_event: Event) -> None:
            try:
                self.async_set_updated_data(self._from_entity())
            except UpdateFailed as err:
                self.async_set_update_error(err)

        self.config_entry.async_on_unload(async_track_time_change(self.hass, next_slot, minute=[0, 15, 30, 45], second=1))
        if self.entity_id:
            self.config_entry.async_on_unload(async_track_state_change_event(self.hass, self.entity_id, changed))

    @property
    def price(self) -> float | None:
        """Price now with the extra."""
        value = self.data.at(time.time()) if self.data else None
        return None if value is None else round(value + self.extra, 6)

    @property
    def slots(self) -> list[list[float]]:
        """Slots of today and later as (milliseconds, price with the extra)."""
        today = dt_util.start_of_local_day().timestamp()
        slots = self.data.slots if self.data else ()
        return [[int(start * 1000), round(price + self.extra, 6)] for start, price in slots if start >= today]
