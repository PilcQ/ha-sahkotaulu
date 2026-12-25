"""Warnings that need more than one reading: a lasting overload and a broken neutral."""

from __future__ import annotations

from dataclasses import dataclass, field

from .models import Phases

MAX_GAP = 90  # seconds between readings before a count starts again
OVERLOAD_TIME = 60  # seconds a phase must stay above the fuse; starting a motor takes less
LOW, HIGH = 207.0, 253.0  # 230 V -10 % and +10 %
FAULT_SPAN = 5  # seconds between the first and the confirming reading
FAULT_HOLD = 60  # seconds of normal voltages before the warning ends


@dataclass(slots=True)
class OverloadWatch:
    """Tells when a phase has been above the main fuse for a while."""

    since: list[float | None] = field(default_factory=lambda: [None, None, None])
    last: float | None = None

    def add(self, now: float, currents: Phases, fuse: float) -> bool | None:
        """Add a reading. None means that a phase is unknown and no other phase is overloaded."""
        if self.last is not None and now - self.last > MAX_GAP:
            self.since = [None, None, None]
        self.last = now
        for n, amps in enumerate(currents):
            if amps is None or abs(amps) <= fuse:
                self.since[n] = None
            elif self.since[n] is None:
                self.since[n] = now
        if any(start is not None and now - start >= OVERLOAD_TIME for start in self.since):
            return True
        return None if None in currents else False


@dataclass(slots=True)
class NeutralWatch:
    """Suspects a broken neutral when one phase is too high while another is too low."""

    first: float | None = None
    last_bad: float | None = None
    active: bool = False
    stamp: float | None = None

    def add(self, now: float, stamp: float | None, voltages: Phases) -> bool | None:
        """Add a reading. The same reading fetched twice (equal stamp) counts once."""
        if stamp is not None and stamp == self.stamp:
            return self._answer(voltages)
        self.stamp = stamp
        known = [volts for volts in voltages if volts is not None]
        if known and max(known) > HIGH and min(known) < LOW:
            if self.first is None or self.last_bad is None or now - self.last_bad > MAX_GAP:
                self.first = now
            self.last_bad = now
            self.active = self.active or now - self.first >= FAULT_SPAN
        elif None not in voltages:
            self.first = None
            if self.last_bad is None or now - self.last_bad >= FAULT_HOLD:
                self.active = False
        return self._answer(voltages)

    def _answer(self, voltages: Phases) -> bool | None:
        if self.active:
            return True
        return None if None in voltages else False
