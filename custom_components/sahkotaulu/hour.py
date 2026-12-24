"""The average power of the running clock hour and where it is heading."""

from __future__ import annotations

from dataclasses import dataclass, field

HOUR = 3600
MAX_GAP = 90  # seconds that one power reading may stand for
COMPLETE = 0.95  # share of the hour that must be measured before it can be a peak


@dataclass(slots=True)
class HourTracker:
    """Adds up bought power. Times are Unix seconds, so a clock hour starts at a multiple of 3600."""

    hour: int | None = None
    watt_seconds: float = 0.0
    measured: float = 0.0
    last_time: float | None = None
    last_power: float | None = None
    finished: list[tuple[int, float]] = field(default_factory=list)

    def add(self, now: float, power: float | None) -> None:
        """Add a reading. The previous one is held until this one."""
        if self.last_time is not None and now <= self.last_time:
            return
        if self.last_time is not None and self.last_power is not None:
            end = min(now, self.last_time + MAX_GAP)
            self._span(self.last_time, end, self.last_power)
        self._roll(int(now // HOUR))
        self.last_time, self.last_power = now, power

    def seed(self, samples: list[tuple[float, float]], step: float, now: float) -> None:
        """Fill the start of this hour from the meter's own history (time, watts)."""
        hour = int(now // HOUR)
        if self.measured or self.last_time is not None:
            return
        self.hour = hour
        for start, power in samples:
            if int(start // HOUR) == hour and start + step <= now:
                self.watt_seconds += power * step
                self.measured += step

    def _span(self, start: float, end: float, power: float) -> None:
        while start < end:
            hour = int(start // HOUR)
            self._roll(hour)
            stop = min(end, (hour + 1) * HOUR)
            self.watt_seconds += power * (stop - start)
            self.measured += stop - start
            start = stop

    def _roll(self, hour: int) -> None:
        if hour == self.hour:
            return
        if self.hour is not None and self.measured >= HOUR * COMPLETE:
            self.finished.append((self.hour * HOUR, self.watt_seconds / self.measured))
        self.hour, self.watt_seconds, self.measured = hour, 0.0, 0.0

    def average(self) -> float | None:
        """Average power so far this hour, in watts."""
        return self.watt_seconds / self.measured if self.measured else None

    def forecast(self, now: float) -> float | None:
        """Average power of the whole hour if the present power goes on."""
        if self.last_power is None or self.hour != int(now // HOUR):
            return None
        elapsed = now - self.hour * HOUR
        average = self.average()
        so_far = self.last_power if average is None else average
        return (so_far * elapsed + self.last_power * (HOUR - elapsed)) / HOUR

    def pop_finished(self) -> list[tuple[int, float]]:
        """Hours measured from start to end since the last call."""
        done, self.finished = self.finished, []
        return done
