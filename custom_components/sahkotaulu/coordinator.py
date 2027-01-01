"""Keeps the latest reading and what is worked out from it."""

from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from typing import TYPE_CHECKING

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    CONF_FUSE,
    CONF_HOUR_LIMIT,
    CONF_ROLE,
    DEFAULT_FUSE,
    DEFAULT_HOUR_LIMIT,
    DOMAIN,
    ROLE_MAIN,
    ROLE_PRODUCTION,
)
from .guard import NeutralWatch, OverloadWatch
from .hour import HourTracker
from .learn import Learner
from .models import BASIS_GRID, NO_PHASES, Phases, Reading, production_current
from .price import PriceCoordinator
from .sources import Source, SourceError

if TYPE_CHECKING:
    from .appliances import ApplianceBook
    from .fee_watch import FeeState, FeeWatch
    from .peaks import PeakBook

_LOGGER = logging.getLogger(__name__)
SOLD_BEFORE = 1.0  # kWh sold so far that shows a home with production
POLL = timedelta(seconds=30)  # only runs when the live readings pause
# A meter tells its power about every ten seconds, and a reader serves only a few live streams at a time.
# Without a stream the next reading is asked for just before it is due, and soon again if it was not there yet.
POLL_NEW = timedelta(seconds=9)
POLL_AGAIN = timedelta(seconds=2)
AGAIN_MOST = 3
LISTEN_AGAIN = 60  # seconds after an unexpected error in the live readings. Polling covers the break
SILENT = 300  # seconds without a reading before the log tells about the hour

type SahkotauluConfigEntry = ConfigEntry[SahkotauluCoordinator]


@dataclass(frozen=True, slots=True)
class Snapshot:
    """What the entities show."""

    reading: Reading
    free: Phases
    hour_forecast: float | None
    hour_average: float | None = None
    finished_hours: tuple[tuple[int, float], ...] = ()
    free_basis: str = BASIS_GRID
    overload: bool | None = None
    neutral_fault: bool | None = None
    fee: FeeState | None = None


class SahkotauluCoordinator(DataUpdateCoordinator[Snapshot]):
    """One meter. Live readings push the next poll further, so polling is the fallback."""

    config_entry: SahkotauluConfigEntry

    def __init__(self, hass: HomeAssistant, entry: SahkotauluConfigEntry, source: Source) -> None:
        """Set up without reading yet."""
        super().__init__(hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=POLL)
        self.source = source
        self.hours = HourTracker()
        self.overload = OverloadWatch()
        self.neutral = NeutralWatch()
        self.prices: PriceCoordinator | None = None
        self.learner: Learner | None = None
        self.book: ApplianceBook | None = None
        self.peaks: PeakBook | None = None
        self.fee: FeeWatch | None = None
        self._told = False  # whether the log knows that the readings have stopped
        self.on_learned: Callable[[], None] | None = None
        self.live = False  # whether the latest reading came from the stream
        self._same = 0  # how many times in a row the reading was the previous one

    @property
    def fuse(self) -> float:
        """Main fuse in amperes."""
        return self.config_entry.options.get(CONF_FUSE, DEFAULT_FUSE)

    @property
    def hour_limit(self) -> float:
        """Limit of the hourly average power in kilowatts."""
        return self.config_entry.options.get(CONF_HOUR_LIMIT, DEFAULT_HOUR_LIMIT)

    async def _async_setup(self) -> None:
        """Fill the beginning of the running hour, when the meter remembers it."""
        try:
            samples, step = await self.source.async_recent_power()
        except SourceError as err:
            _LOGGER.debug("No history from the meter: %s", err)
            return
        self.hours.seed(samples, step, time.time())

    async def _async_update_data(self) -> Snapshot:
        try:
            reading = await self.source.async_read()
        except SourceError as err:
            self.update_interval = POLL_NEW if self.last_update_success else POLL
            last = self.hours.last_time
            if not self._told and last is not None and time.time() - last > SILENT:
                self._told = True
                _LOGGER.warning("No power reading for %s seconds, so the average of this hour may stay incomplete", SILENT)
            raise UpdateFailed(str(err)) from err
        self.live = False
        self._same = 0 if self._is_new(reading) else self._same + 1
        if reading.stamp is None:
            self.update_interval = POLL
        else:
            self.update_interval = POLL_AGAIN if 0 < self._same <= AGAIN_MOST else POLL_NEW
        return self._snapshot(reading)

    async def async_listen(self) -> None:
        """Follow the live readings until the entry is unloaded."""
        while True:
            try:
                return await self.source.async_listen(self._on_reading)
            except Exception:
                _LOGGER.exception("The live readings stopped. They are started again in %s seconds", LISTEN_AGAIN)
            await asyncio.sleep(LISTEN_AGAIN)

    @callback
    def _on_reading(self, reading: Reading) -> None:
        self.live, self._same, self.update_interval = True, 0, POLL
        self.async_set_updated_data(self._snapshot(reading))

    @callback
    def async_recount(self, now: datetime | None = None) -> None:
        """Work out the hour and the power fee without a reading: a new hour began, or the stored hours changed."""
        if self.data is None:
            return
        at = time.time()
        self.hours.tick(at)
        finished = tuple(self.hours.pop_finished())
        if self.peaks:
            self.peaks.async_reading(finished)
        self.data = replace(
            self.data,
            hour_forecast=self.hours.forecast(at),
            hour_average=self.hours.average(),
            finished_hours=finished,
            fee=self.fee.update(at) if self.fee else None,
        )
        self.async_update_listeners()

    def _production(self, reading: Reading) -> Phases | None:
        """Amperes of own production per phase, zeros without production, None when not known."""
        producers = [
            entry
            for entry in self.hass.config_entries.async_entries(DOMAIN, include_disabled=False)
            if entry.data.get(CONF_ROLE) == ROLE_PRODUCTION
        ]
        if producers:
            return production_current(
                entry.runtime_data.data.reading
                if entry.state is ConfigEntryState.LOADED and entry.runtime_data.last_update_success
                else None
                for entry in producers
            )
        sells = (reading.power or 0) < 0 or any(watts is not None and watts < 0 for watts in reading.phase_power)
        return None if sells or (reading.energy_export or 0) > SOLD_BEFORE else (0.0, 0.0, 0.0)

    def _is_new(self, reading: Reading) -> bool:
        """Tell whether this is not the previous reading fetched again."""
        return reading.stamp is None or self.data is None or reading.stamp != self.data.reading.stamp

    def _snapshot(self, reading: Reading) -> Snapshot:
        now = time.time()
        free, basis = NO_PHASES, BASIS_GRID
        if self.config_entry.data[CONF_ROLE] == ROLE_MAIN:
            free, basis = reading.free_current(self.fuse, self._production(reading))
        self._told = False
        self.hours.add(now, reading.power, (reading.energy_import, reading.energy_export))
        finished = tuple(self.hours.pop_finished())
        if self.peaks:
            self.peaks.async_reading(finished)
        a, b, c = reading.phase_power
        if self.learner and a is not None and b is not None and c is not None and self._is_new(reading):
            # Sold power is negative, so a jump is the same with and without own production
            if self.learner.add(now, (a, b, c), whole=basis == BASIS_GRID) and self.on_learned:
                self.on_learned()
        return Snapshot(
            reading=reading,
            free=free,
            hour_forecast=self.hours.forecast(now),
            hour_average=self.hours.average(),
            finished_hours=finished,
            free_basis=basis,
            overload=self.overload.add(now, reading.current, self.fuse),
            neutral_fault=self.neutral.add(now, reading.stamp, reading.voltage),
            fee=self.fee.update(now) if self.fee else None,
        )
