"""The shared model: every meter is turned into this, and nothing after it knows the brand."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

type Phases = tuple[float | None, float | None, float | None]
NO_PHASES: Phases = (None, None, None)
VOLT = 230.0
HOUR = 3600
IDLE = 10.0  # watts below which a producer is taken as stopped

# What the free current stands on
BASIS_GRID = "grid"  # no production, so the grid current is the whole load
BASIS_WITHOUT_PRODUCTION = "without_production"  # known production is counted as if it stopped
BASIS_HIDDEN = "production_hidden"  # production may hide load and its phases are not known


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


@dataclass(frozen=True, slots=True)
class Reading:
    """One reading. A value the meter does not give is None, never zero.

    Power is in watts and positive when bought, negative when sold. Energy is in kilowatt-hours.
    """

    power: float | None = None
    phase_power: Phases = NO_PHASES
    current: Phases = NO_PHASES
    voltage: Phases = NO_PHASES
    energy_import: float | None = None
    energy_export: float | None = None
    stamp: float | None = None  # when the meter took the reading, if it tells

    @property
    def power_import(self) -> float | None:
        """Bought power in watts."""
        return None if self.power is None else max(self.power, 0.0)

    @property
    def power_export(self) -> float | None:
        """Sold power in watts."""
        return None if self.power is None else max(-self.power, 0.0)

    def free_current(self, fuse: float, production: Phases | None = (0.0, 0.0, 0.0)) -> tuple[Phases, str]:
        """How many amperes of new load fit on each phase, and what the answer stands on.

        Own production hides load from the meter: when it stops, the grid carries all of it. So known
        production (amperes per phase) is added to the grid current. None means that the home may have
        production whose phases are not known. The answer then holds only while the production lasts.
        """
        free: list[float | None] = []
        hidden = production is None
        for amps, watts, made in zip(self.current, self.phase_power, production or (0.0, 0.0, 0.0), strict=True):
            if amps is None:
                free.append(None)
                continue
            grid = -abs(amps) if watts is not None and watts < 0 else abs(amps)
            load = grid + (made or 0.0)
            if load < -0.5:  # more is sold than the known production makes
                hidden = True
            free.append(fuse - max(load, 0.0))
        if hidden:
            basis = BASIS_HIDDEN
        else:
            basis = BASIS_WITHOUT_PRODUCTION if any(production or ()) else BASIS_GRID
        return (free[0], free[1], free[2]), basis


def production_current(readings: Iterable[Reading | None]) -> Phases | None:
    """Amperes made on each phase by all producers, or None when it cannot be known."""
    total = [0.0, 0.0, 0.0]
    for reading in readings:
        if reading is None or reading.power is None:
            return None
        power = abs(reading.power)
        if power < IDLE:
            continue
        volts = [v if v else VOLT for v in reading.voltage]
        if any(w is not None for w in reading.phase_power):
            amps = [abs(w or 0.0) / v for w, v in zip(reading.phase_power, volts, strict=True)]
        elif any(a is not None for a in reading.current):
            amps = [abs(a or 0.0) for a in reading.current]
        else:
            return None
        # A phase without a sensor is zero only if the others explain the whole power
        if sum(a * v for a, v in zip(amps, volts, strict=True)) < 0.9 * power - 50:
            return None
        total = [t + a for t, a in zip(total, amps, strict=True)]
    return (total[0], total[1], total[2])
