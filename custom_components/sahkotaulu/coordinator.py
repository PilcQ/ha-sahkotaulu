"""Keeps the latest reading and what is worked out from it."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CONF_FUSE, CONF_HOUR_LIMIT, DEFAULT_FUSE, DEFAULT_HOUR_LIMIT, DOMAIN
from .hour import HourTracker
from .models import Phases, Reading
from .price import PriceCoordinator
from .sources import Source, SourceError

_LOGGER = logging.getLogger(__name__)
POLL = timedelta(seconds=30)  # only runs when the live readings pause

type SahkotauluConfigEntry = ConfigEntry[SahkotauluCoordinator]


@dataclass(frozen=True, slots=True)
class Snapshot:
    """What the entities show."""

    reading: Reading
    free: Phases
    hour_forecast: float | None
    hour_average: float | None = None
    finished_hours: tuple[tuple[int, float], ...] = ()


class SahkotauluCoordinator(DataUpdateCoordinator[Snapshot]):
    """One meter. Live readings push the next poll further, so polling is the fallback."""

    config_entry: SahkotauluConfigEntry

    def __init__(self, hass: HomeAssistant, entry: SahkotauluConfigEntry, source: Source) -> None:
        """Set up without reading yet."""
        super().__init__(hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=POLL)
        self.source = source
        self.hours = HourTracker()
        self.prices: PriceCoordinator | None = None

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
            return self._snapshot(await self.source.async_read())
        except SourceError as err:
            raise UpdateFailed(str(err)) from err

    async def async_listen(self) -> None:
        """Follow the live readings until the entry is unloaded."""
        await self.source.async_listen(self._on_reading)

    @callback
    def _on_reading(self, reading: Reading) -> None:
        self.async_set_updated_data(self._snapshot(reading))

    def _snapshot(self, reading: Reading) -> Snapshot:
        now = time.time()
        self.hours.add(now, reading.power_import)
        return Snapshot(
            reading=reading,
            free=reading.free_current(self.fuse),
            hour_forecast=self.hours.forecast(now),
            hour_average=self.hours.average(),
            finished_hours=tuple(self.hours.pop_finished()),
        )
