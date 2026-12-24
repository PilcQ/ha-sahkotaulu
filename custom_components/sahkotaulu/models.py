"""The shared model: every meter is turned into this, and nothing after it knows the brand."""

from __future__ import annotations

from dataclasses import dataclass

type Phases = tuple[float | None, float | None, float | None]
NO_PHASES: Phases = (None, None, None)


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

    @property
    def power_import(self) -> float | None:
        """Bought power in watts."""
        return None if self.power is None else max(self.power, 0.0)

    @property
    def power_export(self) -> float | None:
        """Sold power in watts."""
        return None if self.power is None else max(-self.power, 0.0)

    def free_current(self, fuse: float) -> Phases:
        """How many amperes of new load fit on each phase.

        A phase that sells counts as unloaded: its production may stop at any moment.
        """
        free: list[float | None] = []
        for amps, watts in zip(self.current, self.phase_power, strict=True):
            if amps is None:
                free.append(None)
            elif watts is not None and watts < 0:
                free.append(float(fuse))
            else:
                free.append(fuse - abs(amps))
        return (free[0], free[1], free[2])
