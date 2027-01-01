"""Keeps the highest hours of each month, so that a power fee can be worked out by any rule."""

from __future__ import annotations

import time
from collections import defaultdict
from collections.abc import Callable
from datetime import timedelta
from typing import Any

import probatio
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import Event, HomeAssistant, ServiceCall, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import CONF_POWER_FEE, CONF_ROLE, CONF_SHADOW, DOMAIN, ROLE_MAIN
from .hour import HourTracker
from .power_fee import Hour, is_night, month_of, months_back
from .storage import WRONG_SHAPE, async_forget_copy, async_set_aside

VERSION = 1
KEEP_MONTHS = 25  # this month and two years before it
KEEP_HOURS = 5  # of the day and of the night in each month
SAVE_EVERY = 120  # seconds between saves of the running hour. A delayed save moves on with every request
CHUNK = timedelta(days=31)
SERVICE_RESET = "reset_power_fee_peaks"


def _store(hass: HomeAssistant, entry_id: str) -> Store[dict[str, Any]]:
    return Store(hass, VERSION, f"{DOMAIN}_power_fee_{entry_id}")


async def async_forget(hass: HomeAssistant, entry_id: str) -> None:
    """Remove the stored hours of a removed meter."""
    store = _store(hass, entry_id)
    await store.async_remove()
    await async_forget_copy(hass, store.key)


class PeakBook:
    """The running hour and the highest hours of a meter with their storage."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, tracker: HourTracker) -> None:
        """Start empty."""
        self.hass = hass
        self.entry = entry
        self.tracker = tracker
        self.hours: list[Hour] = []
        self._filled = False  # whether the statistics have been read
        self._asked = time.time()
        self.on_change: Callable[[], None] | None = None  # the hours changed without a reading
        self._store = _store(hass, entry.entry_id)
        # Without the fee nobody needs the running hour after a power cut, and a memory card is spared
        self.active = bool(entry.options.get(CONF_POWER_FEE) or entry.options.get(CONF_SHADOW))

    async def async_load(self) -> None:
        """Bring back the hours. Call before the first reading."""
        if not (data := await self._store.async_load()):
            return
        try:
            hours = [Hour(int(start), float(kw), bool(estimated)) for start, kw, estimated in data["hours"]]
            filled = bool(data["filled"])
            self.tracker.restore(data["running"], time.time())
        except WRONG_SHAPE:
            await async_set_aside(self.hass, self._store.key, data)
            return  # the hours are looked for in the statistics again
        self.hours, self._filled = hours, filled

    @callback
    def async_start(self) -> None:
        """Save at the end, and look for older hours once."""
        self.entry.async_on_unload(self.hass.bus.async_listen(EVENT_HOMEASSISTANT_STOP, self._stopping))
        if not self._filled:
            self.entry.async_create_background_task(self.hass, self.async_fill(), f"{DOMAIN} highest hours")

    async def _stopping(self, event: Event) -> None:
        await self.async_save()

    def _stored(self) -> dict[str, Any]:
        return {
            "hours": [[hour.start, hour.kw, hour.estimated] for hour in self.hours],
            "filled": self._filled,
            "running": self.tracker.as_dict(),
        }

    async def async_save(self) -> None:
        """Store at once."""
        await self._store.async_save(self._stored())

    @callback
    def async_reading(self, finished: tuple[tuple[int, float], ...]) -> None:
        """Take the hours that a reading finished, and store the running hour now and then."""
        before = self.hours
        for start, watts in finished:
            self.add(Hour(start, round(watts / 1000, 3)))
        if self.hours != before or (finished and self.active):
            self._store.async_delay_save(self._stored)
        elif self.active and time.time() - self._asked >= SAVE_EVERY:
            self._asked = time.time()
            self._store.async_delay_save(self._stored)

    def add(self, *new: Hour) -> None:
        """Keep the highest hours of the day and the night in each month. A measured hour beats an estimate."""
        by_start = {hour.start: hour for hour in self.hours}
        for hour in new:
            old = by_start.get(hour.start)
            if old is None or old.estimated or not hour.estimated:
                by_start[hour.start] = hour
        oldest = months_back(month_of(time.time()), KEEP_MONTHS - 1)
        groups: dict[tuple[str, bool], list[Hour]] = defaultdict(list)
        for hour in by_start.values():
            if (month := month_of(hour.start)) >= oldest:
                groups[month, is_night(hour.start)].append(hour)
        kept = [h for group in groups.values() for h in sorted(group, key=lambda h: -h.kw)[:KEEP_HOURS]]
        self.hours = sorted(kept, key=lambda hour: hour.start)

    def reset(self, month: str, kw: float) -> None:
        """Forget the hours of a month, and start it from a billed power that the user knows."""
        self.hours = [hour for hour in self.hours if month_of(hour.start) != month]
        if kw > 0:
            # At noon the night weight does not change it
            noon = dt_util.start_of_local_day(dt_util.parse_datetime(f"{month}-01 00:00:00")) + timedelta(hours=12)
            self.add(Hour(int(noon.timestamp()), kw, estimated=True))

    async def async_fill(self) -> None:
        """Estimate the hours before this from Home Assistant's own statistics."""
        unique_id = f"{self.entry.unique_id or self.entry.entry_id}_power_import"
        entity_id = er.async_get(self.hass).async_get_entity_id("sensor", DOMAIN, unique_id)
        if entity_id is None or "recorder" not in self.hass.config.components:
            return
        from homeassistant.components.recorder import get_instance  # noqa: PLC0415
        from homeassistant.components.recorder.statistics import statistics_during_period  # noqa: PLC0415

        now = dt_util.utcnow()
        at = dt_util.as_utc(
            dt_util.start_of_local_day(
                dt_util.parse_datetime(f"{months_back(month_of(now.timestamp()), KEEP_MONTHS - 1)}-01 00:00:00")
            )
        )
        while at < now:
            until = min(at + CHUNK, now)
            rows = await get_instance(self.hass).async_add_executor_job(
                statistics_during_period, self.hass, at, until, {entity_id}, "hour", {"power": "W"}, {"mean"}
            )
            self.add(
                *(
                    Hour(int(row["start"]), round(mean / 1000, 3), estimated=True)
                    for row in rows.get(entity_id, [])
                    if (mean := row.get("mean")) is not None
                )
            )
            at = until
        self._filled = True
        await self.async_save()
        if self.on_change:
            self.on_change()


async def _async_reset(call: ServiceCall) -> None:
    """Set the billed power of a month by hand."""
    entry = call.hass.config_entries.async_get_entry(call.data["config_entry_id"])
    if entry is None or entry.domain != DOMAIN or entry.data.get(CONF_ROLE) != ROLE_MAIN:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="no_main_meter")
    if entry.state is not ConfigEntryState.LOADED:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="not_loaded")
    month, now = call.data["month_key"], month_of(time.time())
    if not months_back(now, KEEP_MONTHS - 1) <= month <= now:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="wrong_month")
    book: PeakBook = entry.runtime_data.peaks
    book.reset(month, call.data["kw"])
    await book.async_save()
    if book.on_change:
        book.on_change()


@callback
def async_register(hass: HomeAssistant) -> None:
    """Register the action that corrects a month."""
    hass.services.async_register(
        DOMAIN,
        SERVICE_RESET,
        _async_reset,
        probatio.Schema(
            {
                probatio.Required("config_entry_id"): cv.string,
                probatio.Required("month_key"): cv.matches_regex(r"^\d{4}-(0[1-9]|1[0-2])$"),
                probatio.Required("kw"): probatio.All(probatio.Coerce(float), probatio.Range(min=0, max=250)),
            }
        ),
    )
