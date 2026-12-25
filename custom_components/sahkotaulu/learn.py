"""Recognises appliances from jumps of the phase powers. The user gives every name.

An appliance that switches on lifts the power of its phases by a certain amount, and lowers it by the
same amount when it switches off. That amount is its fingerprint. Everything here is an estimate, so
nothing about the fuse or safety may depend on it.
"""

from __future__ import annotations

import uuid
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, tzinfo
from typing import Any

type Watts = tuple[float, float, float]

JUMP = 150.0  # watts on a phase that begin a step
SETTLED = 120.0  # watts between two readings that end it
SMALLEST = 300.0  # smaller steps drown in other use
GAP = 60.0  # seconds without readings after which the level is not known
RAMP = 60.0  # a longer change is not a switch but a slowly changing load
TOLERANCE = 0.07
SLACK = 60.0
LONGEST_RUN = 24 * 3600.0
TEACH_TIME = 180.0
ASK_TIMES = 3  # how often and on how many days an unknown load must run before it is asked about
ASK_DAYS = 2
ASK_WATTS = 500.0
FINDINGS_MAX = 60
FORGET_AFTER = 30 * 86400.0


@dataclass(frozen=True, slots=True)
class Step:
    """A jump of the phase powers."""

    time: float
    delta: Watts


def _largest(values: Watts) -> float:
    return max(abs(value) for value in values)


def _minus(a: Watts, b: Watts) -> Watts:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _mean(rows: list[Watts]) -> Watts:
    return (
        sum(r[0] for r in rows) / len(rows),
        sum(r[1] for r in rows) / len(rows),
        sum(r[2] for r in rows) / len(rows),
    )


class StepDetector:
    """Finds steps in a stream of readings."""

    def __init__(self) -> None:
        """Start without a level."""
        self._level: deque[Watts] = deque(maxlen=3)
        self._last_time: float | None = None
        self._last: Watts | None = None
        self._since: float | None = None
        self._before: Watts | None = None

    def add(self, now: float, watts: Watts) -> Step | None:
        """Add a reading and return the step that it completes."""
        if self._last is None or self._last_time is None or now - self._last_time > GAP:
            self._restart(now, watts)
            return None
        previous, self._last, self._last_time = self._last, watts, now
        change = _largest(_minus(watts, previous))
        if self._since is None:
            level = _mean(list(self._level))
            if _largest(_minus(watts, level)) <= JUMP:
                self._level.append(watts)
                return None
            self._since, self._before = now, level
            return None
        if change > max(SETTLED, 0.03 * _largest(watts)):
            if now - self._since > RAMP:
                self._restart(now, watts)
            return None
        assert self._before is not None
        delta = _minus(_mean([previous, watts]), self._before)
        since = self._since
        self._restart(now, watts)
        self._level.append(previous)
        return Step(since, delta) if _largest(delta) >= SMALLEST else None

    def _restart(self, now: float, watts: Watts) -> None:
        self._level.clear()
        self._level.append(watts)
        self._last, self._last_time, self._since, self._before = watts, now, None, None


def distance(delta: Watts, fingerprint: Watts) -> float | None:
    """How far a rise is from a fingerprint in watts, or None when it is another load."""
    away = _largest(_minus(delta, fingerprint))
    return away if away <= TOLERANCE * _largest(fingerprint) + SLACK else None


@dataclass(slots=True)
class Load:
    """A load with a fingerprint: a named appliance or a finding without a name."""

    watts: Watts
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    name: str | None = None
    seen: int = 1
    since: float | None = None  # on since
    kwh: float = 0.0
    runs: list[list[float]] = field(default_factory=list)  # start and length in seconds of the latest runs
    hidden: bool = False  # the user did not know or did not want to name it

    @property
    def total(self) -> float:
        """Power of all phases."""
        return sum(self.watts)

    def refine(self, delta: Watts) -> None:
        """Follow small changes, for example of the voltage."""
        self.seen = min(self.seen + 1, 20)
        old = (self.seen - 1) / self.seen
        a, b = self.watts, delta
        self.watts = (
            a[0] * old + b[0] / self.seen,
            a[1] * old + b[1] / self.seen,
            a[2] * old + b[2] / self.seen,
        )

    def stop(self, now: float) -> None:
        """Mark the load off and remember the run."""
        if self.since is not None:
            self.runs = [*self.runs[-29:], [self.since, now - self.since]]
            self.since = None

    def as_dict(self) -> dict[str, Any]:
        """Return what is stored."""
        return {
            "id": self.id,
            "name": self.name,
            "watts": [round(w, 1) for w in self.watts],
            "seen": self.seen,
            "since": self.since,
            "kwh": round(self.kwh, 4),
            "runs": self.runs,
            "hidden": self.hidden,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Load:
        """Restore a stored load."""
        a, b, c = data["watts"]
        return cls(**{**data, "watts": (float(a), float(b), float(c))})


@dataclass(slots=True)
class Lesson:
    """The user is switching an appliance on to teach it."""

    name: str
    started: float
    watts: Watts | None = None
    at: float | None = None

    def expired(self, now: float) -> bool:
        """Tell whether nothing switched on in time."""
        return self.watts is None and now - self.started > TEACH_TIME


class Learner:
    """Named appliances, findings to ask about and the lesson that is going on."""

    def __init__(self) -> None:
        """Start knowing nothing."""
        self.appliances: list[Load] = []
        self.findings: list[Load] = []
        self.lesson: Lesson | None = None
        self._steps = StepDetector()
        self._last: float | None = None

    # Readings

    def add(self, now: float, watts: Watts, whole: bool) -> bool:
        """Add a reading. Whole means that no production hides load. Returns whether something changed."""
        changed = self._count(now)
        step = self._steps.add(now, watts)
        if step is not None:
            changed = (self._rise(step) if sum(step.delta) > 0 else self._fall(step)) or changed
        for load in (*self.appliances, *self.findings):
            if load.since is None:
                continue
            # A missed switch-off shows when the phase takes less than the appliance would
            missing = whole and any(
                full > SMALLEST and now_ < 0.85 * full - SLACK for full, now_ in zip(load.watts, watts, strict=True)
            )
            if missing or now - load.since > LONGEST_RUN:
                load.stop(now)
                changed = True
        return changed

    def _count(self, now: float) -> bool:
        last, self._last = self._last, now
        if last is not None and 0 < now - last <= GAP:
            for load in self.appliances:
                if load.since is not None:
                    load.kwh += load.total * (now - last) / 3.6e6
        if self.lesson and self.lesson.expired(now) and (last is None or not self.lesson.expired(last)):
            return True
        return False

    @staticmethod
    def _best(delta: Watts, loads: list[Load]) -> list[Load]:
        """Find the load nearest to a rise, or two that switched together."""
        near = [(away, [load]) for load in loads if (away := distance(delta, load.watts)) is not None]
        if not near:
            for i, a in enumerate(loads):
                for b in loads[i + 1 :]:
                    both = (a.watts[0] + b.watts[0], a.watts[1] + b.watts[1], a.watts[2] + b.watts[2])
                    if (away := distance(delta, both)) is not None:
                        near.append((away, [a, b]))
        return min(near, key=lambda pair: pair[0])[1] if near else []

    def _rise(self, step: Step) -> bool:
        if self.lesson and self.lesson.watts is None and not self.lesson.expired(step.time):
            self.lesson.watts, self.lesson.at = step.delta, step.time
            return True
        found = self._best(step.delta, [load for load in self.appliances if load.since is None])
        for load in found:
            load.since = step.time
            if len(found) == 1:
                load.refine(step.delta)
        if found:
            return True
        if min(step.delta) < -SLACK:
            return False  # something switched off at the same moment
        idle = [load for load in self.findings if load.since is None]
        one = min(
            (load for load in idle if distance(step.delta, load.watts) is not None),
            key=lambda load: distance(step.delta, load.watts) or 0.0,
            default=None,
        )
        if one is None:
            self._tidy(step.time)
            clean = (max(step.delta[0], 0.0), max(step.delta[1], 0.0), max(step.delta[2], 0.0))
            self.findings.append(Load(clean, since=step.time))
        else:
            one.refine(step.delta)
            one.since = step.time
        return False

    def _fall(self, step: Step) -> bool:
        drop = (-step.delta[0], -step.delta[1], -step.delta[2])
        lesson = self.lesson
        if lesson and lesson.watts and distance(drop, lesson.watts) is not None:
            lesson.at = None  # switched off again before the user answered
        found = self._best(drop, [load for load in self.appliances if load.since is not None])
        if not found:
            asked = {load.id for load in self.questions()}
            for load in self._best(drop, [load for load in self.findings if load.since is not None]):
                load.stop(step.time)
            return {load.id for load in self.questions()} != asked
        for load in found:
            load.stop(step.time)
        return True

    def _tidy(self, now: float) -> None:
        def latest(load: Load) -> float:
            return load.since or (load.runs[-1][0] if load.runs else 0.0)

        kept = [load for load in self.findings if load.hidden or now - latest(load) < FORGET_AFTER]
        spare = sorted((load for load in kept if not load.hidden), key=lambda load: (len(load.runs), latest(load)))
        for load in spare[: max(0, len(kept) - FINDINGS_MAX + 1)]:
            kept.remove(load)
        self.findings = kept

    # What the user sees and does

    def questions(self, zone: tzinfo | None = None) -> list[Load]:
        """Unknown loads that have run often enough to ask about, most used first."""

        def days(load: Load) -> int:
            return len({datetime.fromtimestamp(start, zone).date() for start, _ in load.runs})

        ready = [
            load
            for load in self.findings
            if not load.hidden and load.total >= ASK_WATTS and len(load.runs) >= ASK_TIMES and days(load) >= ASK_DAYS
        ]
        # Two known loads that happened to start together are not a third one
        single = [
            load
            for load in ready
            if len(
                self._best(
                    load.watts,
                    [x for x in (*self.appliances, *self.findings) if x is not load and len(x.runs) > len(load.runs)],
                )
            )
            != 2
        ]
        return sorted(single, key=lambda load: -load.total * sum(length for _, length in load.runs))

    def similar(self, watts: Watts, but: str | None = None) -> str | None:
        """Name of an appliance that this one would be mixed up with."""
        return next((a.name for a in self.appliances if a.id != but and distance(watts, a.watts) is not None), None)

    def teach(self, name: str, now: float) -> None:
        """Wait for the next rise."""
        self.lesson = Lesson(name, now)

    def confirm(self) -> Load | None:
        """Take the rise of the lesson as the named appliance."""
        lesson, self.lesson = self.lesson, None
        if lesson is None or lesson.watts is None:
            return None
        a, b, c = lesson.watts
        # Other small use changes at the same moment: a phase with a hint of power is not a part of it
        edge = 0.1 * _largest(lesson.watts)
        clean = (a if a > edge else 0.0, b if b > edge else 0.0, c if c > edge else 0.0)
        load = Load(clean, name=lesson.name, since=lesson.at)
        self.findings = [f for f in self.findings if distance(clean, f.watts) is None]
        self.appliances.append(load)
        return load

    def name(self, finding_id: str, name: str) -> Load | None:
        """Turn a finding into an appliance."""
        load = next((f for f in self.findings if f.id == finding_id), None)
        if load is not None:
            self.findings.remove(load)
            load.name, load.hidden = name, False
            self.appliances.append(load)
        return load

    def find(self, load_id: str) -> Load | None:
        """Return an appliance or a finding."""
        return next((load for load in (*self.appliances, *self.findings) if load.id == load_id), None)

    def wrong(self, load: Load, now: float) -> None:
        """Mark an appliance as not being on after all, and take back what this run added."""
        if load.since is not None:
            load.kwh = max(0.0, load.kwh - load.total * (now - load.since) / 3.6e6)
            load.since = None

    def as_dict(self) -> dict[str, Any]:
        """Return what is stored."""
        return {
            "saved": self._last,
            "appliances": [load.as_dict() for load in self.appliances],
            "findings": [load.as_dict() for load in self.findings if load.runs or load.hidden],
        }

    def restore(self, data: dict[str, Any], now: float) -> None:
        """Bring back what was stored. After a longer break nobody knows what is on."""
        self.appliances = [Load.from_dict(row) for row in data.get("appliances", [])]
        self.findings = [Load.from_dict(row) for row in data.get("findings", [])]
        if now - (data.get("saved") or 0) > 600:
            for load in (*self.appliances, *self.findings):
                load.since = None


def guess(load: Load, zone: tzinfo | None = None) -> str | None:
    """Suggest a name, as a key that the card translates."""
    if not load.runs:
        return None
    lengths = sorted(length for _, length in load.runs)
    typical = lengths[len(lengths) // 2] / 60
    longest = lengths[-1] / 60
    hours = [datetime.fromtimestamp(start, zone).hour for start, _ in load.runs]
    night = sum(h >= 21 or h < 7 for h in hours) >= 0.7 * len(hours)
    starts = [start for start, _ in load.runs]
    breaks = sorted(b - a for a, b in zip(starts, starts[1:], strict=False))
    cycles = len(breaks) >= 5 and breaks[len(breaks) // 2] < 600  # a thermostat switches it again and again
    top = _largest(load.watts)
    phases = sum(w > 0.5 * top for w in load.watts)
    if phases == 3:
        if load.total >= 9000 and typical >= 40:
            return "car"
        if load.total >= 4500 and longest >= 20 and not night:
            return "sauna"
        if load.total <= 6500 and night and typical >= 20:
            return "water"
        return None
    if phases == 1 and 1300 <= top <= 4000 and typical >= 60:
        return "car"
    if phases == 1 and 800 <= top <= 4000 and cycles:
        return "stove"
    if phases == 1 and 1200 <= top <= 3000 and typical <= 8 and longest <= 12 and not night:
        return "kettle"
    return None
