"""The average power of the running clock hour and where it is heading."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass, field
from typing import Any

HOUR = 3600
QUARTER = 900  # bought and sold energy are netted inside this, as in the billing
CLOCK_BACK = 90  # seconds back that cannot be two readings in the wrong order, so the clock was moved
MAX_GAP = 90  # seconds that one power reading may stand for
COMPLETE = 0.95  # share of the hour that must be measured before it can be a peak
TOO_MUCH = 250_000  # watts that no home takes, so the counter was changed
KWH = 3_600_000  # watt-seconds

type Counters = tuple[float | None, float | None]  # kilowatt-hours bought and sold so far


@dataclass(slots=True)
class HourTracker:
    """Adds up power from the grid. Times are Unix seconds, so a clock hour starts at a multiple of 3600.

    Sold power is negative. It lowers the bought energy of its own quarter, but never below zero.
    """

    hour: int | None = None
    watt_seconds: float = 0.0  # quarters that are over
    quarter: int | None = None
    quarter_seconds: float = 0.0  # watt-seconds of the running quarter, negative when more is sold
    measured: float = 0.0
    last_time: float | None = None
    last_power: float | None = None
    counters: Counters = (None, None)
    fine: bool = False  # whether the counters have been seen to show hundredths
    finished: list[tuple[int, float]] = field(default_factory=list)

    def add(self, now: float, power: float | None, counters: Counters = (None, None)) -> None:
        """Add a reading. The previous one is held until this one, or the counters tell what was used in a break."""
        if self.last_time is not None and now <= self.last_time:
            if self.last_time - now <= CLOCK_BACK:
                return
            self._begin_again()
        # Most counters show more than a tenth. A coarser one cannot tell the energy of a part of an hour
        self.fine = self.fine or (counters[0] is not None and abs(counters[0] * 10 - round(counters[0] * 10)) > 1e-4)
        if self.last_time is not None and self.last_power is not None:
            used = self._from_counters(now, power, counters)
            if used is None:
                self._span(self.last_time, min(now, self.last_time + MAX_GAP), self.last_power)
            else:
                self._span(self.last_time, now, used)
        self._roll(int(now // HOUR))
        self._turn(int(now // QUARTER))
        self.last_time, self.last_power, self.counters = now, power, counters

    def _begin_again(self) -> None:
        """Forget the running hour: the clock was moved back, and the hour would wait until it catches up."""
        self.hour = self.quarter = self.last_time = self.last_power = None
        self.watt_seconds = self.quarter_seconds = self.measured = 0.0
        self.counters = (None, None)

    def _from_counters(self, now: float, power: float | None, counters: Counters) -> float | None:
        """Return the average power of a break inside the hour, or nothing when it cannot be known."""
        if self.last_time is None or now - self.last_time <= MAX_GAP or not self.fine:
            return None
        if int(now // HOUR) != int(self.last_time // HOUR):
            return None  # how the energy was shared between the hours is not known
        (bought, sold), (bought_before, sold_before) = counters, self.counters
        if bought is None or bought_before is None or (sold is None) != (sold_before is None):
            return None
        if sold is None and min(power or 0, self.last_power or 0) < 0:
            return None
        more, less = bought - bought_before, (sold or 0) - (sold_before or 0)
        watts = (more - less) * KWH / (now - self.last_time)
        return watts if more >= 0 and less >= 0 and abs(watts) < TOO_MUCH else None

    def seed(self, samples: list[tuple[float, float]], step: float, now: float) -> None:
        """Fill the start of this hour from the meter's own history (time, watts)."""
        hour = int(now // HOUR)
        if not samples or (self.hour == hour and (self.last_time is not None or self.measured)):
            return
        if self.last_time is not None and self.last_power is not None and self.hour is not None:
            # The stored hour is over. Close it, and begin this one from the samples
            self._span(self.last_time, min(self.last_time + MAX_GAP, (self.hour + 1) * HOUR), self.last_power)
        self.last_time = self.last_power = None
        self._roll(hour)
        for start, power in samples:
            if int(start // HOUR) == hour and start + step <= now:
                self._span(start, start + step, power)

    def as_dict(self) -> dict[str, Any]:
        """Return the running hour for the storage."""
        data = asdict(self)
        del data["finished"]
        return data

    def restore(self, data: Mapping[str, Any], now: float) -> None:
        """Go on from the storage. An hour that is over is closed when the next reading comes."""
        if (data.get("last_time") or now) > now:
            return  # the clock has been moved back
        for key in self.as_dict():
            if key in data:
                setattr(self, key, tuple(data[key]) if key == "counters" else data[key])

    def _span(self, start: float, end: float, power: float) -> None:
        while start < end:
            quarter = int(start // QUARTER)
            self._roll(int(start // HOUR))
            self._turn(quarter)
            stop = min(end, (quarter + 1) * QUARTER)
            self.quarter_seconds += power * (stop - start)
            self.measured += stop - start
            start = stop

    def _turn(self, quarter: int) -> None:
        if quarter != self.quarter:
            self.watt_seconds += max(0.0, self.quarter_seconds)
            self.quarter, self.quarter_seconds = quarter, 0.0

    def _roll(self, hour: int) -> None:
        if hour == self.hour:
            return
        if self.hour is not None and self.measured >= HOUR * COMPLETE:
            self.finished.append((self.hour * HOUR, self.used / self.measured))
        self.hour, self.watt_seconds, self.measured = hour, 0.0, 0.0
        self.quarter, self.quarter_seconds = None, 0.0

    @property
    def used(self) -> float:
        """Watt-seconds of this hour that are billed so far."""
        return self.watt_seconds + max(0.0, self.quarter_seconds)

    def average(self) -> float | None:
        """Average power so far this hour, in watts."""
        return self.used / self.measured if self.measured else None

    def _missing(self, now: float) -> float:
        """Watt-seconds of the time that was not measured. It is taken to be like the rest of the hour so far."""
        average = self.average()
        power = max(0.0, self.last_power or 0.0) if average is None else average
        return max(0.0, now - (self.hour or 0) * HOUR - self.measured) * power

    def spent(self, now: float) -> float | None:
        """Watt-seconds from the start of the hour to this moment."""
        return self.used + self._missing(now) if self.hour == int(now // HOUR) else None

    def tick(self, now: float) -> None:
        """Close an hour that is over without waiting for the next reading, if the last one stands for its end."""
        if self.hour is None or self.last_time is None or self.last_power is None or self.hour >= int(now // HOUR):
            return
        end = (self.hour + 1) * HOUR
        if self.last_time + MAX_GAP < end or now >= end + MAX_GAP:
            return
        self._span(self.last_time, end, self.last_power)
        self._roll(int(now // HOUR))
        self.last_time, self.counters = float(end), (None, None)  # the counters are not known at this moment

    def forecast(self, now: float) -> float | None:
        """Average power of the whole hour if the present power goes on."""
        if self.last_power is None or self.hour != int(now // HOUR):
            return None
        power = max(0.0, self.last_power)
        quarter_ends = (int(now // QUARTER) + 1) * QUARTER
        quarter = max(0.0, self.quarter_seconds + self.last_power * (quarter_ends - now))
        rest = (self.hour + 1) * HOUR - quarter_ends
        return (self.watt_seconds + self._missing(now) + quarter + power * rest) / HOUR

    def pop_finished(self) -> list[tuple[int, float]]:
        """Hours measured from start to end since the last call."""
        done, self.finished = self.finished, []
        return done
