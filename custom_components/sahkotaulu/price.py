"""Price of electricity, in whole currency units per kilowatt-hour."""

from __future__ import annotations

import logging
import time
from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from typing import Any

from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_change
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import (
    CONF_COMPANY,
    CONF_CONTRACT_END,
    CONF_FIXED_FROM,
    CONF_FIXED_MARGIN,
    CONF_FIXED_NEXT,
    CONF_FIXED_OTHER,
    CONF_FUSE,
    CONF_HISTORY,
    CONF_NEXT,
    CONF_POWER_FEE,
    CONF_PRICE_ENTITY,
    CONF_PRICE_EXTRA,
    CONF_PRICE_FIXED,
    CONF_PRICE_SOURCE,
    CONF_SELLER,
    CONF_SELLER_MONTH,
    CONF_TAX,
    CONF_TRANSFER,
    CONF_TRANSFER_CHECKED,
    CONF_TRANSFER_LISTED,
    CONF_TRANSFER_LOW,
    CONF_TRANSFER_MONTH,
    CONF_TRANSFER_PRICE,
    DEFAULT_FUSE,
    DOMAIN,
    PRICE_FIXED,
    PRICE_NONE,
    PRICE_READER,
    PRICE_SENSOR,
    PRICE_SPOT,
    TRANSFER_GENERAL,
    TRANSFER_SEASON,
    TRANSFERS,
)
from .models import HOUR, Prices
from .sources import SourceError, finite
from .sources.cozify import CozifyHan, parse_reader
from .spot import SpotMarket
from .transfer_tariffs import find_tariffs

_LOGGER = logging.getLogger(__name__)
FETCH = timedelta(minutes=5)  # a price changed in the reader is seen soon
CURRENCIES = {"€": "EUR", "kr": "SEK", "£": "GBP"}
MINOR = {"c": "EUR", "snt": "EUR", "cent": "EUR", "cents": "EUR", "öre": "SEK", "øre": "NOK"}
PER = {"kwh": 1.0, "mwh": 0.001, "wh": 1000.0}


@dataclass(frozen=True, slots=True)
class Transfer:
    """What the network company charges, in whole currency units with taxes."""

    kind: str
    high: float
    low: float = 0.0
    tax: float = 0.0
    month: float = 0.0
    company: str = ""
    later: tuple[tuple[float, Transfer], ...] = ()  # known changes (Unix start time, transfer), oldest first

    def in_force(self, when: float) -> Transfer:
        """Transfer with the prices of a moment."""
        return next((transfer for start, transfer in reversed(self.later) if start <= when), self)

    def at(self, when: float) -> float:
        """Transfer price at a moment. Dearer from 7 to 22, in the seasonal tariff only on winter days but Sunday."""
        now = self.in_force(when)
        if self.kind == TRANSFER_GENERAL:
            return now.high
        local = dt_util.as_local(dt_util.utc_from_timestamp(when))
        dear = 7 <= local.hour < 22
        if self.kind == TRANSFER_SEASON:
            dear = dear and local.month in (11, 12, 1, 2, 3) and local.weekday() < 6
        return now.high if dear else now.low


@dataclass(frozen=True, slots=True)
class FixedPrice:
    """The price of a contract in cents, as the parts of the bill, and the energy price that comes next."""

    energy: float
    margin: float = 0.0
    other: float = 0.0
    coming: float | None = None
    day: str | None = None

    @classmethod
    def from_options(cls, options: Mapping[str, Any]) -> FixedPrice:
        """Read the options. Those from before the parts have only one price."""
        energy, margin, other = (
            float(options.get(key) or 0) for key in (CONF_PRICE_FIXED, CONF_FIXED_MARGIN, CONF_FIXED_OTHER)
        )
        return cls(energy, margin, other, options.get(CONF_FIXED_NEXT), options.get(CONF_FIXED_FROM))

    @property
    def begins(self) -> float | None:
        """When the next price begins, at midnight in the time zone of Home Assistant."""
        day = dt_util.parse_date(self.day) if self.day and self.coming is not None else None
        return None if day is None else dt_util.start_of_local_day(day).timestamp()

    def at(self, when: float) -> float:
        """Price of a kilowatt-hour in whole currency units at a moment."""
        begins = self.begins
        energy = self.coming if begins is not None and self.coming is not None and when >= begins else self.energy
        return (energy + self.margin + self.other) / 100

    def form(self) -> dict[str, Any]:
        """Return what the settings show. A price that has begun is the present one."""
        begins = self.begins
        begun = begins is not None and time.time() >= begins
        now = {CONF_FIXED_MARGIN: self.margin, CONF_FIXED_OTHER: self.other}
        if begun:
            return {**now, CONF_PRICE_FIXED: self.coming}
        # Zero is the empty field of a contract that has not been given
        return {
            **now,
            **({CONF_PRICE_FIXED: self.energy} if self.energy else {}),
            **({} if begins is None else {CONF_FIXED_NEXT: self.coming, CONF_FIXED_FROM: self.day}),
        }


@dataclass(frozen=True, slots=True)
class NextContract:
    """A contract of electricity that the user has given before it begins."""

    at: datetime
    options: Mapping[str, Any]  # the options of the price that will be in force

    @classmethod
    def from_options(cls, options: Mapping[str, Any]) -> NextContract | None:
        """Read the options. The moment is in the time zone of Home Assistant."""
        stored = options.get(CONF_NEXT)
        at = dt_util.parse_datetime(stored["at"]) if stored else None
        return cls(at.replace(tzinfo=dt_util.get_default_time_zone()), stored["options"]) if stored and at else None

    @property
    def begins(self) -> float:
        """When the contract begins, as a Unix time."""
        return self.at.timestamp()

    @property
    def source(self) -> str:
        """Where its price comes from."""
        return str(self.options[CONF_PRICE_SOURCE])

    @property
    def fixed(self) -> FixedPrice | None:
        """Its price, when it is known already."""
        return FixedPrice.from_options(self.options) if self.source == PRICE_FIXED else None

    @property
    def extra(self) -> float:
        """Margin of the seller in whole currency units, when it is added to a price that changes."""
        return 0.0 if self.source == PRICE_FIXED else float(self.options.get(CONF_PRICE_EXTRA) or 0) / 100


def price_source(options: Mapping[str, Any], reader: bool) -> str:
    """Tell where the price comes from. Options from before the choice have at most a sensor."""
    if source := options.get(CONF_PRICE_SOURCE):
        return str(source)
    if options.get(CONF_PRICE_ENTITY):
        return PRICE_SENSOR
    return PRICE_READER if reader else PRICE_NONE


def parse_transfer(options: Mapping[str, Any]) -> Transfer | None:
    """Read the transfer from the options, where the prices are in cents, or from the price list of the company."""
    if (kind := options.get(CONF_TRANSFER)) not in TRANSFERS:
        return None
    company = options.get(CONF_COMPANY, "")
    if options.get(CONF_TRANSFER_LISTED):
        fuse = options.get(CONF_FUSE, DEFAULT_FUSE)
        parts = [
            (
                dt_util.start_of_local_day(tariff.start).timestamp(),
                Transfer(kind, tariff.high / 100, tariff.low / 100, tariff.tax / 100, tariff.month(fuse) or 0, company),
            )
            for tariff in find_tariffs(company, kind, fuse, dt_util.now().date(), bool(options.get(CONF_POWER_FEE)))
        ]
        if parts:
            return replace(parts[0][1], later=tuple(parts[1:]))
    high, low, tax = (float(options.get(key, 0)) / 100 for key in (CONF_TRANSFER_PRICE, CONF_TRANSFER_LOW, CONF_TAX))
    return Transfer(kind, high, low, tax, float(options.get(CONF_TRANSFER_MONTH, 0)), company)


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
    current = finite(value)
    slots = []
    for key in ("raw_today", "raw_tomorrow"):
        rows = attributes.get(key)
        for row in rows if isinstance(rows, list | tuple) else []:
            if isinstance(row, Mapping):
                start, price = _start(row.get("start")), finite(row.get("value"))
                if start is not None and price is not None:
                    slots.append((start, price * factor))
    return Prices(currency, None if current is None else current * factor, tuple(sorted(slots)))


class PriceCoordinator(DataUpdateCoordinator[Prices]):
    """Keeps the prices and adds the margin of the seller, the transfer and the electricity tax."""

    def __init__(self, hass: HomeAssistant, entry: Any, reader: CozifyHan | None) -> None:
        """Choose between the spot price, the reader, a fixed price and a price sensor."""
        self.source = source = price_source(entry.options, reader is not None)
        self.next = NextContract.from_options(entry.options)
        self.entity_id: str | None = entry.options.get(CONF_PRICE_ENTITY) if source == PRICE_SENSOR else None
        self.fixed = FixedPrice.from_options(entry.options) if source == PRICE_FIXED else None
        self.spot = SpotMarket(hass, entry, reader) if source == PRICE_SPOT else None
        self.extra = float(entry.options.get(CONF_PRICE_EXTRA, 0)) / 100 if self.fixed is None else 0.0
        self.transfer = parse_transfer(entry.options)
        # The price list that the transfer follows, or nothing when the user typed the prices
        self.listed: str = entry.options.get(CONF_COMPANY, "") if entry.options.get(CONF_TRANSFER_LISTED) else ""
        # The day when the user saved the typed prices. Older settings do not have it.
        self.typed: str = "" if self.listed else entry.options.get(CONF_TRANSFER_CHECKED, "")
        self.seller: str = entry.options.get(CONF_SELLER, "")
        self.month = float(entry.options.get(CONF_SELLER_MONTH, 0))  # the fee of the seller
        self.ends: str = entry.options.get(CONF_CONTRACT_END) or ""  # the last day of the contract
        # The card asks for its receipt again when this changes
        self.changes = sum(len(old) for old in (entry.options.get(CONF_HISTORY) or {}).values())
        self._reader = reader
        self._spot: bool | None = None  # the latest known choice in the reader
        interval = None if self.entity_id or self.fixed is not None else FETCH
        super().__init__(hass, _LOGGER, config_entry=entry, name=f"{DOMAIN} price", update_interval=interval)

    @property
    def origin(self) -> str:
        """Where the price comes from, for the card."""
        if self.fixed is not None:
            return PRICE_FIXED
        if self.spot:
            return f"{PRICE_SPOT}_{self.spot.source}"
        if self.entity_id:
            return PRICE_SENSOR
        return PRICE_READER if self._spot is None else "cozify_spot" if self._spot else "cozify_fixed"

    @property
    def backup(self) -> bool:
        """Tell whether the spot price of this moment came from the backup."""
        return self.spot is not None and self.spot.source != self.spot.first

    async def _async_update_data(self) -> Prices:
        if self.entity_id:
            return self._from_entity()
        if self.fixed is not None:
            return Prices(self.hass.config.currency, self.fixed.at(time.time()))
        if self.spot:
            return await self._from_market(self.spot)
        try:
            assert self._reader is not None
            if (spot := await self._reader.async_uses_spot()) is not None:
                self._spot = spot
            return parse_reader(await self._reader.async_prices(), self._spot)
        except SourceError as err:
            raise UpdateFailed(str(err)) from err

    async def _from_market(self, market: SpotMarket) -> Prices:
        try:
            return await market.async_prices()
        except SourceError as err:
            raise UpdateFailed(str(err)) from None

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
        """Price now with everything that is paid for a kilowatt-hour."""
        now = time.time()
        value = self.fixed.at(now) if self.fixed else self.data.at(now) if self.data else None
        return None if value is None else self._whole(now, value)

    def _whole(self, when: float, price: float, extra: float | None = None) -> float:
        added = self.transfer.at(when) + self.transfer.in_force(when).tax if self.transfer else 0.0
        return round(price + (self.extra if extra is None else extra) + added, 6)

    def _slot(self, when: float, price: float) -> float | None:
        """Whole price of a slot with the contract that is in force then. Nothing when it is not known yet."""
        later = self.next
        if later is None or when < later.begins:
            return self._whole(when, price)
        if later.fixed:
            return self._whole(when, later.fixed.at(when), 0.0)
        # The same market goes on with another margin
        same = later.source == self.source and (not self.entity_id or later.options.get(CONF_PRICE_ENTITY) == self.entity_id)
        return self._whole(when, price, later.extra) if same else None

    @property
    def coming(self) -> dict[str, float] | None:
        """The next fixed price, whole, and when it begins in milliseconds."""
        now = time.time()
        begins = self.fixed.begins if self.fixed else None
        if self.fixed and begins is not None and begins > now and (self.next is None or begins < self.next.begins):
            return {"from": int(begins * 1000), "price": self._whole(begins, self.fixed.at(begins))}
        if self.next is None or self.next.fixed is None or self.next.begins <= now:
            return None
        begins = self.next.begins
        return {"from": int(begins * 1000), "price": self._whole(begins, self.next.fixed.at(begins), 0.0)}

    @property
    def next_contract(self) -> dict[str, Any] | None:
        """The contract that the user has given in advance, for the card. The price is without the transfer and the tax."""
        later = self.next
        if later is None or later.begins <= time.time():
            return None
        return {
            "from": int(later.begins * 1000),
            "company": later.options.get(CONF_SELLER) or "",
            "origin": later.source,
            "price": round(later.fixed.at(later.begins), 6) if later.fixed else None,
            "margin": round(later.extra, 6),
            "month_fee": float(later.options.get(CONF_SELLER_MONTH) or 0),
        }

    @property
    def slots(self) -> list[list[float]]:
        """Slots of today and later as (milliseconds, whole price)."""
        today = dt_util.start_of_local_day().timestamp()
        slots = self.data.slots if self.data else ()
        if self.data and self.data.current is not None and not slots and not self.entity_id:
            hours = [today + n * HOUR for n in range(48)]
            begins = [start for start, _ in self.transfer.later] if self.transfer else []
            if self.fixed and self.fixed.begins is not None:
                begins.append(self.fixed.begins)
            if self.fixed and self.next and self.next.fixed:
                begins.append(self.next.begins)
            changes = any(hours[0] < start <= hours[-1] for start in begins)
            if changes or (self.transfer and self.transfer.kind != TRANSFER_GENERAL):
                # The electricity costs the same around the clock, but the transfer does not, or a new price begins
                slots = tuple((when, self.fixed.at(when) if self.fixed else self.data.current) for when in hours)
        prices = ((start, self._slot(start, price)) for start, price in slots if start >= today)
        return [[int(start * 1000), price] for start, price in prices if price is not None]
