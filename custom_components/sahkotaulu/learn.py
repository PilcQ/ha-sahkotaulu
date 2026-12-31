"""Recognises appliances from jumps of the phase powers. The user gives every name.

An appliance that switches on lifts the power of its phases by a certain amount, and lowers it by the
same amount when it switches off. That amount is its fingerprint. Everything here is an estimate, so
nothing about the fuse or safety may depend on it.

An appliance may have parts, such as the plates of a cooker or the lamps of a home. It is one
appliance to the user and runs while any part does. A part has its own fingerprint, or it is an
entity of Home Assistant whose power somebody else tells.
"""

from __future__ import annotations

import uuid
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, tzinfo
from itertools import pairwise
from typing import Any

type Watts = tuple[float, float, float]

JUMP = 150.0  # watts on a phase that begin a step
SETTLED = 120.0  # watts between two readings that end it
SMALLEST = 300.0  # smaller steps drown in other use
GAP = 60.0  # seconds without readings after which the level is not known
RAMP = 60.0  # a longer change is not a clear switch: it only tells of a known appliance
LONG_RAMP = 180.0
LONG_GAP = 600.0  # after a longer break the change of the level tells nothing
STAGES = 90.0  # an appliance with several relays switches on within this time
TOLERANCE = 0.07
CREEP = (0.75, 1.4)  # how much the power of a compressor may change during a run
STARTS = (0.8, 1.25)  # start powers of one compressor against each other
RUNS_MAX = 100
RUNS_KEPT = 8 * 86400.0  # older runs than this are dropped when there are more than 30
ODD = 0.3  # how much one phase may differ from the two others when a small helper switches at another moment
SLACK = 60.0
LONGEST_RUN = 24 * 3600.0
TEACH_TIME = 180.0
LONGEST_PAUSE = 1200.0  # a longer rest between two runs is not the pause of a thermostat
SHORTEST_HEAT = 120.0  # and a shorter run is not its heating
PAUSE = 600.0  # an appliance still runs when thermostats have kept its recognised parts off this long
MIXED_PARTS = 8  # more recognised parts than this in one appliance are not combined with each other
MIXED_MOST = 4  # how many parts may switch during one step
PLUG_SEES = 45.0  # how long before a step the own meter of an appliance may have shown the change
PLUG_LATE = 25.0  # a change that no step has explained by then may belong to a step that came first
PLUG_FRESH = 60.0  # and how old that step may be
IDLE = 2.0  # watts of an entity that count as being off
TOGETHER = 0.7  # share of the runs of an unknown load during an appliance that hints at a part of it
ASK_TIMES = 3  # how often and on how many days an unknown load must run before it is asked about
ASK_DAYS = 2
ASK_SPREAD = 4 * 3600.0  # or how far apart its runs are, for loads that run around the clock
ASK_WATTS = 500.0  # smaller unknown loads belong to the other use, unless the user sets another limit
STAYS = 60.0  # an unknown load that is on this long can be named at once
PULSES = 3  # a kettle boils in one go: this many short runs in a row are a thermostat, such as that of a plate
PULSE = 120.0  # the longest of such runs and of the rests between them
KETTLES = ("vedenkeit", "kettle")
COOKERS = ("liesi", "hella", "levy", "keittotaso", "cooker", "stove", "hob", "cooktop", "hot plate")
BREW = 2700.0  # a coffee maker heats long first, and then keeps the coffee warm with short runs this long
LONG_HEAT = 150.0  # a plate at half power is not on this long in one go, but a coffee maker is
COOKING = 600  # s, another plate was on so lately that cooking goes on
ABOUT = 40  # W, two known powers are about as near to a step
LEVELS = (0.2, 0.93)  # a lower power of a plate as a share of all of it
LEVELS_MAX = 3  # how many of them are remembered for a plate
FINDINGS_MAX = 60
FORGET_AFTER = 30 * 86400.0


@dataclass(frozen=True, slots=True)
class Step:
    """A jump of the phase powers."""

    time: float
    delta: Watts
    sure: bool = True  # False when other things may have changed too, as after a break in the readings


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


@dataclass(frozen=True, slots=True)
class Blip:
    """A load that went on and off again so soon that no step was seen."""

    time: float
    end: float
    peak: Watts
    kwh: Watts  # of each phase


class StepDetector:
    """Finds steps in a stream of readings."""

    def __init__(self, known: Callable[[Watts], bool] = lambda delta: False) -> None:
        """Start without a level. Known tells whether a change of one phase is that of a known appliance."""
        self._known = known
        self._level: deque[Watts] = deque(maxlen=3)
        self._last_time: float | None = None
        self._last: Watts | None = None
        self._since: float | None = None
        self._before: Watts | None = None
        self._sure = True
        self._path: list[tuple[float, Watts]] = []  # the readings of a step that is going on
        self.blip: Blip | None = None  # what went on and off again before the readings settled

    @property
    def settled(self) -> bool:
        """Tell whether no step is going on."""
        return self._since is None

    def add(self, now: float, watts: Watts) -> Step | None:
        """Add a reading and return the step that it completes."""
        self.blip = None
        if self._last is None or self._last_time is None or now - self._last_time > GAP:
            pause = None if self._last_time is None else now - self._last_time
            before = self._before if self._since is not None else _mean(list(self._level)) if self._level else None
            self._restart(now, watts)
            if before is not None and pause is not None and pause <= LONG_GAP:
                self._since, self._before, self._sure, self._path = now, before, False, [(now, watts)]
            return None
        previous, previous_time = self._last, self._last_time
        self._last, self._last_time = watts, now
        change = _largest(_minus(watts, previous))
        if self._since is None:
            level = _mean(list(self._level))
            if _largest(_minus(watts, level)) <= JUMP:
                self._level.append(watts)
                return None
            self._since, self._before, self._path = now, level, [(now, watts)]
            return None
        if change > max(SETTLED, 0.03 * _largest(watts)):
            if _largest(_minus(watts, self._before or watts)) <= JUMP and previous_time == self._since:
                self._back(now)
                self._restart(now, watts)
                return None
            if (step := self._one_phase(now, watts, previous)) is not None:
                return step
            self._sure = self._sure and now - self._since <= RAMP
            if now - self._since > LONG_RAMP:
                self._restart(now, watts)
            self._path.append((now, watts))
            return None
        assert self._before is not None
        delta = _minus(_mean([previous, watts]), self._before)
        since, sure = self._since, self._sure
        if sure and _largest(_minus(previous, self._before)) <= JUMP:
            self._path.pop()  # the last one is already the level
            self._back(previous_time)
        self._restart(now, watts)
        self._level.append(previous)
        return Step(since, delta, sure) if _largest(delta) >= SMALLEST else None

    def _back(self, now: float) -> None:
        """Tell what was on for a moment when the readings are back where they were before it."""
        assert self._before is not None and self._since is not None
        if not self._path:
            return  # another phase only seemed to change when an appliance switched
        rows = [(time, _minus(watts, self._before)) for time, watts in self._path]
        peak = (max(r[0] for _, r in rows), max(r[1] for _, r in rows), max(r[2] for _, r in rows))
        if _largest(peak) < SMALLEST or min(min(r) for _, r in rows) < -JUMP or now - self._since > PULSE:
            return
        ends = [*(time for time, _ in rows[1:]), now]
        a, b, c = (sum(r[n] * (end - time) for (time, r), end in zip(rows, ends, strict=True)) / 3.6e6 for n in range(3))
        self.blip = Blip(self._since, now, peak, (a, b, c))

    def _one_phase(self, now: float, watts: Watts, previous: Watts) -> Step | None:
        """Finish the step of a known appliance on one phase although another phase has begun to change."""
        assert self._before is not None and self._since is not None
        limit = max(SETTLED, 0.03 * _largest(watts))
        moving = [n for n in range(3) if abs(watts[n] - previous[n]) > limit]
        done = [n for n in range(3) if abs(previous[n] - self._before[n]) > JUMP]
        if not self._sure or len(done) != 1 or done[0] in moving:
            return None
        settled = _mean([previous, watts])
        delta = _only(_minus(settled, self._before), done)
        if _largest(delta) < SMALLEST or not self._known(delta):
            return None
        since = self._since
        a, b, c = (settled[n] if n in done else self._before[n] for n in range(3))
        self._since, self._before, self._path = now, (a, b, c), [(now, watts)]
        return Step(since, delta)

    def _restart(self, now: float, watts: Watts) -> None:
        self._level.clear()
        self._level.append(watts)
        self._last, self._last_time, self._since, self._before = watts, now, None, None
        self._sure = True


def distance(delta: Watts, fingerprint: Watts) -> float | None:
    """How far a rise is from a fingerprint in watts, or None when it is another load."""
    away = _largest(_minus(delta, fingerprint))
    return away if away <= TOLERANCE * _largest(fingerprint) + SLACK else None


def common(ratios: list[float], spread: float) -> float | None:
    """Return how much three phases have changed together, or None when they have not.

    One phase may differ, because a pump or a heater inside the appliance switches a little earlier or later.
    """
    a, b, c = sorted(ratios)
    low = b - a <= c - b
    if (b - a if low else c - b) >= spread:
        return None
    if c - a < spread:
        return (a + b + c) / 3
    return (a + b) / 2 if low and c - b <= ODD else (b + c) / 2 if not low and b - a <= ODD else None


def varies(delta: Watts, load: Load) -> bool:
    """Whether a rise is that of a compressor, which starts with a different power in different weather."""
    if not _three_phase(load):
        return False
    change = common([now / before for now, before in zip(delta, load.watts, strict=True)], 0.1)
    if change is None:
        return False
    if load.drop is None:  # not known to vary: two phases must fit as such
        slack = TOLERANCE * _largest(load.watts) + SLACK
        return sum(abs(away) <= slack for away in _minus(delta, load.watts)) >= 2
    return STARTS[0] <= change <= STARTS[1]


def clean(delta: Watts) -> Watts:
    """Leave out phases with a hint of power: other small use changed there at the same moment."""
    edge = 0.1 * _largest(delta)
    a, b, c = delta
    return (a if a > edge else 0.0, b if b > edge else 0.0, c if c > edge else 0.0)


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
    run: float = 0.0  # kilowatt-hours of this run
    used: list[float] | None = None  # start of the latest run whose energy was counted, and its kilowatt-hours
    dawn: float | None = 0.0  # kwh when this day began, None when not known
    parts: list[Load] = field(default_factory=list)  # with parts, watts is the power of all of them together
    twins: int = 0  # a part: how many others like it are on at the same time
    last: float | None = None  # with parts: when any of them was last on
    held: float | None = None  # with parts: when a recognised one was last on
    entity: str | None = None  # a part that is not recognised but is an entity with a power
    rated: float | None = None  # its power in watts when the entity only tells on or off
    measured: float | None = None  # its power now, None when not known
    drop: Watts | None = None  # the usual fall, when the power creeps during a run
    muted: bool = False  # the user left it in the background: its steps are explained but it is not shown
    icon: str | None = None  # the user chose it, otherwise it comes from the name
    note: str | None = None  # free text of the user about the appliance
    paused: bool = False  # a thermostat probably keeps it off for a moment
    low: Watts | None = None  # a plate: its power now while it runs with less than all of it
    levels: list[Watts] = field(default_factory=list)  # a plate: the lower powers that it has been seen to use

    @property
    def level(self) -> Watts:
        """Power now of each phase when it is on."""
        return self.low or self.watts

    @property
    def total(self) -> float:
        """Power of all phases, on average over a run."""
        return (sum(self.watts) + sum(self.drop)) / 2 if self.drop else sum(self.watts)

    @property
    def needs(self) -> Watts | None:
        """The most that each phase carries when all of it is on, or None when a part's phase is not known."""
        if any(part.entity is not None for part in self.parts):
            return None
        whole = [self.watts, self.drop or self.watts]
        if self.parts:
            tops = [part.needs or part.watts for part in self.parts]
            whole = [(sum(w[0] for w in tops), sum(w[1] for w in tops), sum(w[2] for w in tops))]
        a, b, c = clean((max(w[0] for w in whole), max(w[1] for w in whole), max(w[2] for w in whole)))
        return (max(a, 0.0), max(b, 0.0), max(c, 0.0))

    @property
    def leaves(self) -> list[Load]:
        """What can be recognised from a jump: the parts without an entity, or the appliance itself."""
        return [part for part in self.parts if part.entity is None] if self.parts else [self]

    @property
    def recognised(self) -> float:
        """Power now of what is recognised. Zero while a thermostat pauses every part."""
        return sum(
            (sum(leaf.low) if leaf.low else leaf.total) * (1 + leaf.twins) for leaf in self.leaves if leaf.since is not None
        )

    @property
    def power(self) -> float:
        """Power now."""
        return self.recognised + sum(part.measured or 0.0 for part in self.parts)

    @property
    def estimated(self) -> bool:
        """Tell whether any of the power is not measured."""
        return bool(self.leaves) or any(part.rated is not None for part in self.parts)

    def start(self, now: float) -> None:
        """Mark the load on."""
        self.since, self.run, self.used = now, 0.0, [now, 0.0]

    def count(self, kwh: float, at: float) -> None:
        """Add energy from the given time to the run that goes on, or take it back."""
        if self.since is not None and self.used and self.used[0] == self.since <= at:
            self.used = [self.since, max(0.0, self.used[1] + kwh)]

    def spent(self, now: float) -> float | None:
        """Return the energy of the run that goes on or of the latest one, None when not known."""
        if self.since is not None:
            start, length = self.since, max(0.0, now - self.since)
        elif self.runs:
            start, length = self.runs[-1]
        else:
            return None
        if self.used and self.used[0] == start:
            return self.used[1]
        # The run began before it had a name, or was moved here from another appliance
        return None if self.parts else self.total * length / 3.6e6

    @property
    def today(self) -> float | None:
        """Return the energy of this day, None when it is not known how the day began."""
        return None if self.dawn is None else max(0.0, self.kwh - self.dawn)

    def split(self) -> None:
        """Make an appliance without parts the first part of itself. Its id, name and energy stay."""
        if not self.parts:
            self.parts = [Load(self.watts, seen=self.seen, since=self.since, low=self.low, levels=self.levels)]
            self.low, self.levels = None, []
            self.last = self.held = self.since

    def follow(self, now: float) -> bool:
        """Run while any part does and over the pauses of a thermostat. Returns whether that changed."""
        if not self.parts:
            return False
        a, b, c = (sum(part.watts[n] for part in self.parts) for n in range(3))
        self.watts = (a, b, c)
        on = [part.since for part in self.parts if part.since is not None]
        if on:
            self.last = now
            if any(leaf.since is not None for leaf in self.leaves):
                self.held = now
            if self.since is None:
                self.start(min(on))
                return True
        elif self.since is not None and now - (self.held or 0) > PAUSE:
            self.stop(max(self.last or 0, self.since))
            return True
        return False

    def pause(self, now: float) -> bool:
        """Tell from the earlier pauses whether a thermostat keeps it off. Returns whether that changed."""
        was, self.paused = self.paused, False
        if self.since is None and not self.parts and self.runs:
            latest = self.runs[-6:]
            pauses = [
                b[0] - a[0] - a[1]
                for a, b in pairwise(latest)
                if a[1] >= SHORTEST_HEAT and b[1] >= SHORTEST_HEAT and 0 <= b[0] - a[0] - a[1] <= LONGEST_PAUSE
            ]
            start, length = latest[-1]
            if pauses and length >= SHORTEST_HEAT:
                self.paused = now - start - length <= min(LONGEST_PAUSE, 1.5 * max(pauses) + 60)
        return was != self.paused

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
            runs = [*self.runs[1 - RUNS_MAX :], [self.since, now - self.since]]
            self.runs = [run for n, run in enumerate(runs) if n >= len(runs) - 30 or now - run[0] < RUNS_KEPT]
            self.since, self.twins, self.low = None, 0, None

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
            "run": round(self.run, 4),
            "used": self.used and [self.used[0], round(self.used[1], 4)],
            "dawn": None if self.dawn is None else round(self.dawn, 4),
            "parts": [part.as_dict() for part in self.parts],
            "twins": self.twins,
            "last": self.last,
            "held": self.held,
            "entity": self.entity,
            "rated": self.rated,
            "drop": self.drop and [round(w, 1) for w in self.drop],
            "icon": self.icon,
            "note": self.note,
            "muted": self.muted,
            "low": self.low and [round(w, 1) for w in self.low],
            "levels": [[round(w, 1) for w in level] for level in self.levels],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Load:
        """Restore a stored load."""
        a, b, c = data["watts"]
        parts = [cls.from_dict(part) for part in data.get("parts", [])]
        drop = tuple(float(w) for w in data["drop"]) if data.get("drop") else None
        low = tuple(float(w) for w in data["low"]) if data.get("low") else None
        levels = [(float(x), float(y), float(z)) for x, y, z in data.get("levels", [])]
        watts = (float(a), float(b), float(c))
        return cls(**{"dawn": None, **data, "watts": watts, "parts": parts, "drop": drop, "low": low, "levels": levels})


def boils(load: Load) -> bool:
    """Whether the user calls it a kettle, which stays on until the water boils."""
    return not load.parts and any(word in (load.name or "").lower() for word in KETTLES)


def _only(watts: Watts, phases: list[int]) -> Watts:
    """Leave the other phases out."""
    a, b, c = (w if n in phases else 0.0 for n, w in enumerate(watts))
    return (a, b, c)


def lower(load: Load) -> list[Watts]:
    """Return the lower powers of a plate: those that it has used, and half until more is known.

    Many plates have two heating coils and use one of them on the lower settings, but the shares differ.
    """
    a, b, c = load.watts
    return [*load.levels, (a / 2, b / 2, c / 2)]


def nearest(delta: Watts, load: Load) -> tuple[float, Watts] | None:
    """Find the lower power of a plate that a change fits, and how far it is."""
    near = [(away, level) for level in lower(load) if (away := distance(delta, level)) is not None]
    return min(near, key=lambda row: row[0], default=None)


def pulses(runs: list[list[float]]) -> int:
    """Count the short runs with short rests at the end of the list. A kettle does not run so."""
    count = 0
    for n in range(len(runs) - 1, -1, -1):
        start, length = runs[n]
        if length >= PULSE or (count and runs[n + 1][0] - start - length > PULSE):
            break
        count += 1
    return count if count >= PULSES else 0


def _three_phase(load: Load) -> bool:
    return min(load.watts) > 0.5 * _largest(load.watts)


@dataclass(slots=True)
class Lesson:
    """The user is switching an appliance on to teach it."""

    name: str
    started: float
    watts: Watts | None = None
    at: float | None = None
    # One round for an appliance with parts: started is then the time of the latest jump
    parts: list[Load] | None = None
    load_id: str | None = None  # the appliance that gets more parts
    familiar: bool = False  # the latest jump was a part that is already known

    def expired(self, now: float) -> bool:
        """Tell whether nothing switched on in time."""
        return self.watts is None and now - self.started > TEACH_TIME


class Plug:
    """The latest readings of an appliance that has a meter of its own, such as a plug."""

    def __init__(self) -> None:
        """Start without readings."""
        self.seen: deque[tuple[float, float]] = deque()
        self.phase: int | None = None  # learned from the steps

    def add(self, now: float, power: float | None) -> None:
        """Add a reading, and forget those that no step can belong to any more."""
        if power is None:
            self.seen.clear()
            return
        self.seen.append((now, power))
        while len(self.seen) > 2 and now - self.seen[1][0] > PLUG_SEES:
            self.seen.popleft()

    @property
    def change(self) -> float:
        """How much the power has changed since the last explained step."""
        return self.seen[-1][1] - self.seen[0][1] if self.seen else 0.0

    @property
    def since(self) -> float:
        """When the change was first seen."""
        start, change = self.seen[0][1], self.change
        return next(when for when, power in self.seen if abs(power - start) >= 0.8 * abs(change))

    def explained(self) -> None:
        """Start again from the present power."""
        while len(self.seen) > 1:
            self.seen.popleft()

    def rest(self, delta: Watts) -> Watts | None:
        """Take the change out of a step. None when the step does not contain it."""
        change = self.change
        if abs(change) < SMALLEST / 2:
            return None
        slack = TOLERANCE * abs(change) + SLACK
        fits = [n for n in range(3) if delta[n] * change > 0 and abs(delta[n]) >= abs(change) - slack]
        if self.phase in fits:
            fits = [self.phase]
        if fits:
            n = min(fits, key=lambda n: abs(delta[n] - change))
            if len(fits) == 1:
                self.phase = n
            left = [w - change if k == n else w for k, w in enumerate(delta)]
            a, b, c = (0.0 if abs(w) <= slack else w for w in left)
            return (a, b, c)
        if abs(sum(delta) - change) <= slack and all(w * change > 0 for w in delta):
            return (0.0, 0.0, 0.0)  # a meter of three phases
        return None


class Learner:
    """Named appliances, findings to ask about and the lesson that is going on."""

    def __init__(self) -> None:
        """Start knowing nothing."""
        self.appliances: list[Load] = []
        self.findings: list[Load] = []
        self.smallest = ASK_WATTS  # watts of the smallest unknown load to show
        self.lesson: Lesson | None = None
        self.read: Callable[[Load], float | None] = lambda part: None  # power of a part that is an entity
        self._steps = StepDetector(self._alone)
        self._loose: list[tuple[Step, Load]] = []  # latest rises that nothing explained
        self._last: float | None = None
        self._plugs: dict[str, Plug] = {}
        self._fresh: tuple[Step, list[Load]] | None = None  # the latest rise and what it switched on
        self._resumed: tuple[float, Watts] | None = None  # when a plate last went on after a rest, and its power
        self._rows: dict[str, tuple[float, Watts, int, list[Watts]]] = {}  # before a row of runs, and its rises
        self._lowered: dict[str, float] = {}  # when a plate went on with less power

    # Readings

    def add(self, now: float, watts: Watts, whole: bool) -> bool:
        """Add a reading. Whole means that no production hides load. Returns whether something changed."""
        changed = self._count(now)
        step = self._steps.add(now, watts)
        self._read_plugs(now)
        if self._steps.blip is not None:
            changed = self._short_heat(self._steps.blip) or changed
        if step is not None:
            step = self._own_meters(step)
        parts = [] if step is None else self._apart(step)
        for part in parts[:-1]:
            changed = (self._rise(part) if sum(part.delta) > 0 else self._fall(part)) or changed
        step = parts[-1] if parts else None
        before = {load.id for load in (*self._leaves(), *self.findings) if load.since is not None}
        if step is not None and not step.sure:
            changed = self._mix(step) or self._together(step.time, step.delta) or changed
        elif step is not None:
            changed = (self._rise(step) if sum(step.delta) > 0 else self._fall(step)) or changed
            if sum(step.delta) > 0:
                on = [load for load in (*self._leaves(), *self.findings) if load.since is not None and load.id not in before]
                self._fresh = (step, on)
        changed = self._late_meter(now) or changed
        for load in (*self._leaves(), *self.findings):
            if load.since is None:
                continue
            # A missed switch-off shows when the phase takes less than the appliance would
            missing = (
                whole
                and self._steps.settled
                and any(full > SMALLEST and now_ < 0.85 * full - SLACK for full, now_ in zip(load.level, watts, strict=True))
            )
            if missing or now - load.since > LONGEST_RUN:
                load.stop(now)
                changed = True
        for load in self.appliances:
            changed = self._entities(load, now) or changed
            if whole and self._steps.settled:
                changed = self._too_many(load, watts, now) or changed
            changed = load.follow(now) or changed
            changed = load.pause(now) or changed
            changed = self._not_its_pulses(load) or changed
        changed = self._plate_pulses() or changed
        changed = self._first_heat() or changed
        return self._long_heat(now, watts) or changed

    def _plates(self) -> list[tuple[Load, Load]]:
        """Return the plates of cookers with the appliance that each belongs to."""
        return [
            (leaf, load)
            for load in self.appliances
            if not load.muted and any(word in (load.name or "").lower() for word in COOKERS)
            for leaf in load.leaves
            if not _three_phase(leaf)
        ]

    def _resumes(self, step: Step) -> bool:
        """Go on with a plate that was on a moment ago, with the same power or with half of it."""
        near: list[tuple[bool, float, Load]] = []
        others: list[float] = []  # how far the plates are that have not been on
        for leaf, _ in self._plates():
            if leaf.since is not None:
                continue
            fresh = bool(leaf.runs) and step.time - sum(leaf.runs[-1]) <= PULSE
            if (away := distance(step.delta, leaf.watts)) is not None:
                if fresh:
                    near.append((False, away, leaf))
                else:
                    others.append(away)
            elif fresh and (less := nearest(step.delta, leaf)):
                near.append((True, less[0], leaf))
        if not near:
            return self._swapped(step)
        less, away, plate = min(near, key=lambda row: row[1])
        if min(others, default=away) < away:
            return False  # another plate fits better
        plate.start(step.time)
        plate.low = clean(step.delta) if less else None
        self._resumed = (step.time, clean(step.delta))
        return True

    def _short_heat(self, blip: Blip) -> bool:
        """Count heatings that are too short to settle. The low settings of plates have such, if cooking goes on."""
        phases = [n for n in range(3) if blip.peak[n] > JUMP]
        cooking = any(
            leaf.since is not None or (leaf.runs and blip.time - sum(leaf.runs[-1]) <= COOKING) for leaf, _ in self._plates()
        )
        if self.lesson or not cooking or len(phases) == 3:
            return False
        found = []
        for n in phases:
            idle = [(leaf, whole) for leaf, whole in self._plates() if leaf.since is None and leaf.watts[n] >= SMALLEST]
            # A reading may be an average over the time before it, so it can be less than the power of the plate
            if blip.peak[n] > (1 + TOLERANCE) * sum(leaf.watts[n] for leaf, _ in idle) + SLACK:
                return False
            found.append((n, *min(idle, key=lambda row: abs(row[0].watts[n] - blip.peak[n]))))
        for n, plate, whole in found:
            whole.kwh += blip.kwh[n]
            plate.runs = [*plate.runs, [blip.time, blip.end - blip.time]][-RUNS_MAX:]
            if whole is not plate:
                if whole.since is None:
                    whole.start(blip.time)
                whole.count(blip.kwh[n], blip.time)
                whole.last = whole.held = blip.end
        return bool(found)

    def _swapped(self, step: Step) -> bool:
        """Notice that one plate had taken the place of another with almost the same power, which made no step."""
        plates = [leaf for leaf, _ in self._plates()]
        for on in plates:
            if on.since is None:
                continue
            if on.low is not None and (own := distance(step.delta, on.watts)) is not None:
                # What looked like less of this plate was another one, and now this one goes on
                others = [a for a in self._leaves() if a.since is None and not any(a is leaf for leaf in plates)]
                lately = step.time - self._lowered.get(on.id, 0.0) <= PULSE
                if not lately and any(
                    (away := distance(step.delta, a.watts)) is not None and away + ABOUT < own for a in others
                ):
                    continue
                near = [
                    (away, leaf)
                    for leaf in plates
                    if leaf.since is None and (away := _largest(_minus(on.low, leaf.watts))) < SMALLEST
                ]
                if near:
                    min(near, key=lambda row: row[0])[1].start(on.since)
                    on.low, on.since = None, step.time
                    return True
            if distance(step.delta, on.level) is None:
                continue
            for off in plates:
                fresh = off.since is None and off.runs and step.time - sum(off.runs[-1]) <= COOKING
                if fresh and _largest(_minus(on.level, off.watts)) < SMALLEST:
                    off.start(step.time)
                    return True
        return False

    def _likely(self, now: float, delta: Watts, found: list[Load]) -> list[Load]:
        """Prefer a plate to something else that is about as near while another plate is on or was on a moment ago."""
        plates = [leaf for leaf, _ in self._plates()]
        if len(found) == 2:
            # Thermostats switch often, so two at once are more likely two plates than a plate and something else
            idle = [leaf for leaf in plates if leaf.since is None]
            some = [any(load is leaf for leaf in plates) for load in found]
            return (self._best(delta, idle) or found) if any(some) and not all(some) else found
        if len(found) != 1 or (own := distance(delta, found[0].watts)) is None:
            return found
        if any(found[0] is leaf for leaf in plates) or found[0].parts:
            return found
        cooking = any(leaf.since is not None or (leaf.runs and now - sum(leaf.runs[-1]) <= COOKING) for leaf in plates)
        near = [
            (away, leaf)
            for leaf in plates
            if leaf.since is None and (away := distance(delta, leaf.watts)) is not None and away <= own + ABOUT
        ]
        return [min(near, key=lambda row: row[0])[1]] if cooking and near else found

    def _long_heat(self, now: float, watts: Watts) -> bool:
        """Give a long run to the appliance that it fits better, such as a coffee maker right after cooking."""
        if self._resumed is None:
            return False
        since, power = self._resumed
        plate, whole = next(((leaf, load) for leaf, load in self._plates() if leaf.since == since), (None, None))
        if (
            plate is None
            or whole is None
            or any(p > SMALLEST and w < 0.85 * p - SLACK for p, w in zip(power, watts, strict=True))
        ):
            self._resumed = None  # it went off, if only for one reading: a thermostat
            return False
        if now - since < LONG_HEAT:
            return False
        self._resumed = None
        own = distance(power, plate.watts)
        # A plate at full power is also on this long, and one that was just in use is likelier than a coffee maker
        used = [
            (away, leaf, load)
            for leaf, load in self._plates()
            if leaf.since is None
            and leaf.runs
            and since - sum(leaf.runs[-1]) <= COOKING
            and (away := distance(power, leaf.watts)) is not None
        ]
        if used and own is None:
            _, leaf, load = min(used, key=lambda row: row[0])
            plate.since, plate.low = None, None
            leaf.start(since)
            if load is not whole:
                kwh = sum(power) * (now - since) / 3.6e6
                whole.kwh, load.kwh = max(0.0, whole.kwh - kwh), load.kwh + kwh
                load.follow(now)
                whole.count(-kwh, since)
                load.count(kwh, since)
            return True
        idle = [a for a in self.appliances if a is not whole and not a.parts and a.since is None and not a.muted]
        fits = [(away, a) for a in idle if (away := distance(power, a.watts)) is not None and (own is None or away < own)]
        if not fits:
            return False
        kwh = whole.run if whole is plate else sum(plate.level) * (now - since) / 3.6e6
        whole.kwh, whole.run = max(0.0, whole.kwh - kwh), max(0.0, whole.run - kwh)
        other = min(fits, key=lambda fit: fit[0])[1]
        whole.count(-kwh, since)
        other.start(since)
        other.count(kwh, since)
        other.kwh, other.run = other.kwh + kwh, kwh
        plate.since, plate.low = None, None
        return True

    def _alone(self, delta: Watts) -> bool:
        """Whether a change of one phase is a known appliance that goes on or off."""
        rise = sum(delta) > 0
        change = delta if rise else _minus((0.0, 0.0, 0.0), delta)
        plates = [leaf for leaf, _ in self._plates()]
        for leaf in self._leaves():
            if _three_phase(leaf) or (leaf.since is None) != rise:
                continue
            if distance(change, leaf.level) is not None:
                return True
            if leaf.low is not None or not any(leaf is plate for plate in plates):
                continue
            if any(distance(change, level if rise else _minus(leaf.watts, level)) is not None for level in lower(leaf)):
                return True
        # Two plates of one phase
        able = [leaf for leaf in plates if (leaf.since is None) == rise]
        return any(
            distance(change, _minus(a.level, _minus((0.0, 0.0, 0.0), b.level))) is not None
            for n, a in enumerate(able)
            for b in able[n + 1 :]
        )

    def _beside_three(self, step: Step) -> list[Step]:
        """Take a three-phase appliance apart from something of one phase that switched at the same moment.

        A heat pump may start just as a plate goes off. The two phases that the plate does not use tell of the pump.
        """
        found: list[tuple[float, list[Step]]] = []
        for load in self._leaves():
            if not _three_phase(load):
                continue
            a, b, c = load.watts if load.since is None else _minus((0.0, 0.0, 0.0), load.drop or load.watts)
            ratios = [now / usual for now, usual in zip(step.delta, (a, b, c), strict=True)]
            for n in range(3):
                x, y = (ratios[m] for m in range(3) if m != n)
                share = (x + y) / 2
                if abs(x - y) >= 0.1 or not STARTS[0] <= share <= STARTS[1]:
                    continue
                three = (a * share, b * share, c * share)
                rest = _only(_minus(step.delta, three), [n])
                if abs(rest[n]) >= SMALLEST and self._alone(rest):
                    found.append((abs(x - y), [Step(step.time, three), Step(step.time, rest)]))
        return min(found, key=lambda row: row[0])[1] if found else []

    def _apart(self, step: Step) -> list[Step]:
        """Take apart what known appliances did on different phases at the same moment, such as two plates."""
        phases = [n for n in range(3) if abs(step.delta[n]) >= SMALLEST]
        if not step.sure or len(phases) < 2 or self.lesson:
            return [step]
        if pair := self._beside_three(step):
            return pair
        rise = sum(step.delta) > 0
        change = step.delta if rise else _minus((0.0, 0.0, 0.0), step.delta)
        loads = [load for load in (*self._leaves(), *self.findings) if (load.since is None) == rise]
        if any(distance(change, load.level) is not None or varies(change, load) for load in loads):
            return [step]
        parts = [_only(step.delta, [n]) for n in phases]
        known = [self._alone(part) for part in parts]
        against = min(step.delta[n] for n in phases) < 0 < max(step.delta[n] for n in phases)
        if all(known) or (against and any(known)):
            return [Step(step.time, part) for part in parts]
        return [step]

    def _not_its_pulses(self, load: Load) -> bool:
        """Move the runs of a thermostat to the plate or the unknown load that they are from.

        They were taken for a kettle or for another appliance with the power of a plate.
        """
        if load.parts or load.since is not None or not (count := pulses(load.runs)):
            return False
        cooking = self._plates()
        if any(load is leaf for leaf, _ in cooking):
            return False
        plates = [
            (away, leaf, whole)
            for leaf, whole in cooking
            for power in (leaf.watts, *lower(leaf))
            if (away := distance(load.watts, power)) is not None
        ]
        first = load.runs[-count][0]
        used = any(first - start - length <= BREW for start, length in load.runs[:-count])
        if not plates and not used and (after := self._new_level(load, first)):
            plates = [(0.0, *after)]
        brewed = any(length >= PULSE and first - start - length <= BREW for start, length in load.runs[:-count])
        if not boils(load) and (not plates or brewed):
            return False
        runs, load.runs = load.runs[-count:], load.runs[:-count]
        kwh = 0.0 if load.muted else load.total * sum(length for _, length in runs) / 3.6e6
        load.kwh, load.run, watts = max(0.0, load.kwh - kwh), 0.0, load.watts
        if (kept := self._rows.pop(load.id, None)) and kept[0] == runs[0][0]:
            _, load.watts, load.seen, rises = kept
            watts = _mean(rises)
        if plates:
            _, plate, whole = min(plates, key=lambda row: row[0])
            self._learn_level(plate, watts)
            whole.kwh += kwh
            whole.count(kwh, runs[0][0])
            for one in {id(x): x for x in (plate, whole)}.values():
                new = [run for run in runs if all(run[0] >= a + b or sum(run) <= a for a, b in one.runs)]
                one.runs = sorted([*one.runs, *new])[-RUNS_MAX:]
            return True
        near = [f for f in self.findings if f.since is None and distance(watts, f.watts) is not None]
        one = min(near, key=lambda f: distance(watts, f.watts) or 0.0, default=None)
        if one is None:
            self._tidy(runs[-1][0])
            one = Load(watts, seen=count)
            self.findings.append(one)
        one.runs = sorted([*one.runs, *runs])[-RUNS_MAX:]
        return True

    def _new_level(self, load: Load, first: float) -> tuple[Load, Load] | None:
        """Find the plate that heated right before a row of short runs with less power on the same phase."""
        phase = max(range(3), key=lambda n: load.watts[n])
        near = [
            (first - start - length, plate, whole)
            for plate, whole in self._plates()
            for start, length in plate.runs[-PULSES:]
            if 0 <= first - start - length <= PULSE
            and _largest(_minus(load.watts, _only(load.watts, [phase]))) < SLACK
            and LEVELS[0] * plate.watts[phase] <= load.watts[phase] <= LEVELS[1] * plate.watts[phase]
        ]
        return min(near, key=lambda row: row[0])[1:] if near else None

    @staticmethod
    def _learn_level(plate: Load, watts: Watts) -> None:
        """Remember a lower power that a plate uses."""
        if distance(watts, plate.watts) is not None:
            return
        for n, level in enumerate(plate.levels):
            if distance(watts, level) is not None:
                plate.levels[n] = _mean([level, watts])
                return
        plate.levels = [*plate.levels, clean(watts)][-LEVELS_MAX:]

    def _plate_pulses(self) -> bool:
        """Give the pulses of an unknown load to the plate that they are from."""
        changed = False
        for finding in list(self.findings):
            if finding.since is not None or not (count := pulses(finding.runs)):
                continue
            first = finding.runs[-count][0]
            found = None
            near = [(less[0], leaf, whole) for leaf, whole in self._plates() if (less := nearest(finding.watts, leaf))]
            if near:
                found = min(near, key=lambda row: row[0])[1:]
            elif len(finding.runs) == count:  # what has run before without the stove is something else
                found = self._new_level(finding, first)
            if found is None:
                continue
            plate, whole = found
            self._learn_level(plate, finding.watts)
            runs, finding.runs = finding.runs[-count:], finding.runs[:-count]
            kwh = finding.total * sum(length for _, length in runs) / 3.6e6
            whole.kwh += kwh
            whole.count(kwh, runs[0][0])
            for one in {id(x): x for x in (plate, whole)}.values():
                new = [run for run in runs if all(run[0] >= a + b or sum(run) <= a for a, b in one.runs)]
                one.runs = sorted([*one.runs, *new])[-RUNS_MAX:]
            if not finding.runs:
                self.findings = [other for other in self.findings if other is not finding]
            changed = True
        return changed

    def _first_heat(self) -> bool:
        """Move the first heating of a plate to it when it was taken for something alike, such as a hair dryer.

        The pulses that follow it at once tell that it was the plate.
        """
        changed = False
        for plate, whole in self._plates():
            if not (count := pulses(plate.runs)):
                continue
            first = plate.runs[-count][0]
            for load in self.appliances:
                if load is whole or load.parts or load.since is not None or not load.runs:
                    continue
                start, length = load.runs[-1]
                # A coffee maker has short runs of its own after a long one
                own = any(pulses(load.runs[: n + 1]) for n in range(len(load.runs)))
                if own or not 0 <= first - start - length <= PULSE or distance(load.watts, plate.watts) is None:
                    continue
                if any(start < a + b and a < start + length for a, b in plate.runs):
                    continue
                load.runs = load.runs[:-1]
                kwh = 0.0 if load.muted else load.total * length / 3.6e6
                load.kwh, load.run = max(0.0, load.kwh - kwh), 0.0
                if (kept := self._rows.pop(load.id, None)) and kept[0] == start:
                    _, load.watts, load.seen, _ = kept
                whole.kwh += kwh
                whole.count(kwh, start)
                for one in {id(x): x for x in (plate, whole)}.values():
                    one.runs = sorted([*one.runs, [start, length]])[-RUNS_MAX:]
                changed = True
        return changed

    def _pulsing(self, load: Load, step: Step) -> bool:
        """Whether a rise that would fit a kettle continues the pulses of an unknown load that fits better."""
        if not boils(load) or (own := distance(step.delta, load.watts)) is None:
            return False
        return any(
            (away := distance(step.delta, finding.watts)) is not None
            and away < own
            and step.time - sum(finding.runs[-1]) <= PULSE
            for finding in self.findings
            if finding.since is None and pulses(finding.runs)
        )

    def _row_starts(self, load: Load, step: Step) -> None:
        """Remember an appliance as it was before a row of runs, in case it is not that one after all."""
        kept = self._rows.get(load.id)
        if kept is None or not load.runs or step.time - sum(load.runs[-1]) > PULSE:
            kept = self._rows[load.id] = (step.time, load.watts, load.seen, [])
        kept[3].append(step.delta)

    def _leaves(self) -> list[Load]:
        return [leaf for load in self.appliances for leaf in load.leaves]

    def _read_plugs(self, now: float) -> None:
        """Follow the appliances whose power is measured. A light with a given power is only an estimate."""
        parts = [part for load in self.appliances for part in load.parts if part.entity and part.rated is None]
        self._plugs = {part.id: self._plugs.get(part.id) or Plug() for part in parts}
        for part in parts:
            self._plugs[part.id].add(now, self.read(part))

    def _own_meters(self, step: Step) -> Step | None:
        """Take out of a step what the own meters of appliances explain. None when nothing is left to recognise."""
        delta, found = step.delta, False
        for plug in sorted(self._plugs.values(), key=lambda plug: -abs(plug.change)):
            if (rest := plug.rest(delta)) is not None:
                delta, found = rest, True
                plug.explained()
        if not found:
            return step
        return Step(step.time, delta, step.sure) if _largest(delta) >= SMALLEST else None

    def _late_meter(self, now: float) -> bool:
        """Correct a guess when the own meter of another appliance tells afterwards that the power was its."""
        if self._fresh is None:
            return False
        step, loads = self._fresh
        for plug in self._plugs.values():
            if plug.change < SMALLEST or not PLUG_LATE <= now - plug.since <= PLUG_SEES:
                continue
            rest = plug.rest(step.delta)
            if rest is None or _largest(rest) > 0 or not -SLACK <= plug.since - step.time <= PLUG_FRESH:
                continue
            for load in loads:
                load.since = None
            self.findings = [f for f in self.findings if f.runs or f.since is not None or f.hidden]
            plug.explained()
            self._fresh = None
            return True
        return False

    def _entities(self, load: Load, now: float) -> bool:
        """Read the parts that are entities. Returns whether one went on or off."""
        changed = False
        for part in load.parts:
            if part.entity is None:
                continue
            part.measured = self.read(part)
            on = (part.measured or 0.0) > IDLE
            if on != (part.since is not None):
                part.since = now if on else None
                changed = True
        return changed

    @staticmethod
    def _too_many(load: Load, watts: Watts, now: float) -> bool:
        """Switch parts off until the phases can carry the rest: a switch-off was missed."""
        changed = False
        for n in range(3):
            while True:
                on = [part for part in load.parts if part.since is not None and part.level[n] > SMALLEST]
                over = sum(part.level[n] * (1 + part.twins) for part in on) * 0.85 - SLACK - watts[n]
                if not on or over <= 0:
                    break
                enough = [part for part in on if part.level[n] * 0.85 >= over]
                off = min(enough, key=lambda part: part.level[n]) if enough else max(on, key=lambda part: part.level[n])
                if off.twins:
                    off.twins -= 1
                else:
                    off.stop(now)
                changed = True
        return changed

    def _count(self, now: float) -> bool:
        last, self._last = self._last, now
        if last is not None and 0 < now - last <= GAP:
            for load in (load for load in self.appliances if not load.muted):
                kwh = load.power * (now - last) / 3.6e6
                load.kwh += kwh
                load.count(kwh, now)
                load.run += load.recognised * (now - last) / 3.6e6
        if self.lesson and self.lesson.expired(now) and (last is None or not self.lesson.expired(last)):
            return True
        return False

    @staticmethod
    def _best(delta: Watts, loads: list[Load]) -> list[Load]:
        """Find the load nearest to a rise, or two that switched together."""
        near = [(away, [load]) for load in loads if (away := distance(delta, load.level)) is not None]
        if not near:
            for i, a in enumerate(loads):
                for b in loads[i + 1 :]:
                    both = (a.level[0] + b.level[0], a.level[1] + b.level[1], a.level[2] + b.level[2])
                    if (away := distance(delta, both)) is not None:
                        near.append((away, [a, b]))
        return min(near, key=lambda pair: pair[0])[1] if near else []

    def _rise(self, step: Step) -> bool:
        if self.lesson and self.lesson.watts is None and not self.lesson.expired(step.time):
            if self.lesson.parts is None:
                self.lesson.watts, self.lesson.at = step.delta, step.time
                return True
            if self._part_rise(self.lesson, step):
                return True
        if self._resumes(step):
            return True
        idle = [load for load in self._leaves() if load.since is None and not self._pulsing(load, step)]
        found = self._likely(step.time, step.delta, self._best(step.delta, idle))
        if not found:
            # Two equal plates on one phase cannot be told apart, but both use power
            twins = [
                part
                for load in self.appliances
                for part in load.leaves
                if load.parts and part.since is not None and not part.twins
            ]
            near = [part for part in twins if distance(step.delta, part.watts) is not None]
            if near:
                min(near, key=lambda part: distance(step.delta, part.watts) or 0.0).twins = 1
                return True
        if not found:
            found = [load for load in self._leaves() if load.since is None and varies(step.delta, load)][:1]
        if not found and self._mix(step):
            return True
        for load in found:
            self._row_starts(load, step)
            load.start(step.time)
            if len(found) == 1:
                load.refine(step.delta)
        if found or self._together(step.time, step.delta):
            return True
        # A heater takes a little less when it gets warm. A bigger fall is something that switched off
        warm = [load.watts for load in (*self._leaves(), *self.findings) if load.since is not None]
        if any(step.delta[n] < -SLACK - 0.08 * sum(watts[n] for watts in warm) for n in range(3)):
            return False
        self._unknown_rise(step)
        return False

    def _mix(self, step: Step) -> bool:
        """Explain a step by parts of one appliance that switched on and off at the same time.

        The thermostats of plates cut in and out independently, so one may go off just as another goes on.
        """
        if self.lesson and self.lesson.parts is not None:
            return False
        best: tuple[float, list[tuple[Load, int]]] | None = None
        # Plates that were taught one by one are a cooker too
        plates = [leaf for leaf, whole in self._plates() if leaf is whole]
        for parts in (plates, *(load.leaves for load in self.appliances if load.parts)):
            if not 1 <= len(parts) <= MIXED_PARTS:
                continue
            # Another known appliance may have switched at the same moment too
            others = [leaf for leaf in self._leaves() if not any(leaf is part for part in parts)]
            for more in ([], *([other] for other in others)):
                mix = self._mixture(step.delta, [*parts, *more], [load for load in self.appliances if not load.parts])
                if mix and more and not _three_phase(more[0]) and parts is plates:
                    mix = (mix[0] + ABOUT, mix[1])  # plates switch often, so they alone explain it better
                if mix and (best is None or mix[0] < best[0]):
                    best = mix
        if best is None:
            return False
        rise = step.delta if sum(step.delta) > 0 else _minus((0.0, 0.0, 0.0), step.delta)
        known = [finding for finding in self.findings if len(finding.runs) >= 2 or finding.since is not None]
        if any((away := distance(rise, finding.watts)) is not None and away < best[0] for finding in known):
            return False  # an unknown load that has been seen before explains it better
        cooking = [leaf for leaf, _ in self._plates()]
        off = [part for part, change in best[1] if change < 0 and any(part is leaf for leaf in cooking)]
        on = [part for part, change in best[1] if change > 0 and not any(part is leaf for leaf in cooking)]
        if len(best[1]) == 2 and off and on and off[0].low is None and (less := nearest(on[0].level, off[0])):
            self._lowered[off[0].id] = step.time
            # What is left is the plate itself, not a coffee maker that went on just then
            off[0].low = less[1]
            return True
        for part, change in best[1]:
            for _ in range(abs(change)):
                if change < 0:
                    self._off(part, step.time)
                elif part.since is None:
                    part.start(step.time)
                else:
                    part.twins += 1
        return True

    @staticmethod
    def _mixture(delta: Watts, parts: list[Load], single: list[Load]) -> tuple[float, list[tuple[Load, int]]] | None:
        """Find the changes of parts that add up to a step. Two equal plates may be one part that is on twice.

        An appliance without parts is there only once.
        """
        found: list[tuple[float, list[tuple[Load, int]]]] = []

        def look(at: int, rest: Watts, left: int, taken: list[tuple[Load, int]], moved: float) -> None:
            if at == len(parts):
                away = _largest(rest)
                # On a phase that did not change, one may cancel another only if it shows on the other phases
                quiet = [n for n in range(3) if abs(delta[n]) < JUMP]
                for n in quiet:
                    there = [part for part, _ in taken if part.level[n] >= SMALLEST]
                    if there and all(part.level[m] < SMALLEST for part in there for m in range(3) if m not in quiet):
                        return
                if taken and away <= SLACK + 0.03 * moved:
                    # The simplest explanation wins when two are about as near
                    twice = sum(part.twins + (part.since is not None) + change > 1 for part, change in taken)
                    found.append((away + SLACK * (MIXED_MOST - left - 1 + twice), taken))
                return
            part = parts[at]
            count = 0 if part.since is None else 1 + part.twins
            most = 1 if any(part is one for one in single) else 2
            for change in range(-count, max(most - count, 0) + 1):
                if abs(change) <= left:
                    a, b, c = (rest[n] - change * part.level[n] for n in range(3))
                    more = [*taken, (part, change)] if change else taken
                    look(at + 1, (a, b, c), left - abs(change), more, moved + abs(change) * part.total)

        look(0, delta, MIXED_MOST, [], 0.0)
        return min(found, key=lambda mix: mix[0], default=None)

    def _together(self, now: float, delta: Watts) -> bool:
        """Find a known appliance that switched on in stages or together with something else."""
        # What has already switched off is not a stage of something that is on
        self._loose = [
            (step, load)
            for step, load in self._loose
            if now - step.time <= STAGES and load.since is not None and load in self.findings
        ]
        a, b, c = (delta[n] + sum(step.delta[n] for step, _ in self._loose) for n in range(3))
        for rise, stages in ((delta, []), ((a, b, c), self._loose)):
            if (pair := self._part_of_rise(rise)) is None:
                continue
            load, rest = pair
            load.start(stages[0][0].time if stages else now)
            for _, finding in stages:  # they were pieces of this one
                finding.since = None
                if not finding.runs:
                    self.findings = [f for f in self.findings if f is not finding]
            self._loose = []
            if _largest(rest) >= SMALLEST:
                self._unknown_rise(Step(now, rest))
            return True
        return False

    def _part_of_rise(self, delta: Watts) -> tuple[Load, Watts] | None:
        """Find a known appliance inside a rise and what is left of the rise."""
        known = [finding for finding in self.findings if finding.since is None and len(finding.runs) >= 2]
        fits = []
        for load in self._leaves():
            if load.since is not None:
                continue
            slack = TOLERANCE * _largest(load.watts) + SLACK
            rest = _minus(delta, load.watts)
            if min(rest) < -slack:
                continue
            same = sum(abs(w) <= slack for w in rest)
            left = (max(rest[0], 0.0), max(rest[1], 0.0), max(rest[2], 0.0))
            # Two phases that fit tell enough of a three-phase appliance. Of others the rest must be familiar
            if (_three_phase(load) and same >= 2) or any(distance(left, finding.watts) is not None for finding in known):
                a, b, c = (w if w > slack else 0.0 for w in left)
                fits.append((load, (a, b, c)))
        return max(fits, key=lambda fit: fit[0].total) if fits else None

    def _unknown_rise(self, step: Step) -> None:
        idle = [load for load in self.findings if load.since is None]
        one = min(
            (load for load in idle if distance(step.delta, load.watts) is not None),
            key=lambda load: distance(step.delta, load.watts) or 0.0,
            default=None,
        )
        if one is None:
            one = next((load for load in idle if varies(step.delta, load)), None)
        if one is None:
            self._tidy(step.time)
            rise = (max(step.delta[0], 0.0), max(step.delta[1], 0.0), max(step.delta[2], 0.0))
            one = Load(rise, since=step.time)
            self.findings.append(one)
        else:
            one.refine(step.delta)
            one.since = step.time
        self._loose.append((step, one))

    def _part_rise(self, lesson: Lesson, step: Step) -> bool:
        """Collect a part in a lesson. False when the jump is for the usual recognising."""
        if lesson.parts is None or min(step.delta) < -SLACK:
            return False
        lesson.started, lesson.familiar = step.time, True
        target = self.find(lesson.load_id or "")
        if target and self._best(step.delta, [leaf for leaf in target.leaves if leaf.since is None]):
            return False
        same = next((part for part in lesson.parts if distance(step.delta, part.watts) is not None), None)
        if same is None:
            lesson.familiar = False
            lesson.parts.append(Load(clean(step.delta), since=step.time))
        elif same.since is None:
            same.start(step.time)
        else:
            same.twins = 1
        return True

    def _fall(self, step: Step) -> bool:
        drop = (-step.delta[0], -step.delta[1], -step.delta[2])
        lesson = self.lesson
        if lesson and lesson.watts and distance(drop, lesson.watts) is not None:
            lesson.at = None  # switched off again before the user answered
        if lesson:
            lesson.familiar = False
        if lesson and lesson.parts:
            off = self._best(drop, [part for part in lesson.parts if part.since is not None])
            for part in off:
                self._off(part, step.time)
            if off:
                lesson.started = step.time
                return True
        on = [load for load in self._leaves() if load.since is not None]
        found = self._best(drop, on)
        unknown = [load for load in self.findings if load.since is not None]
        if not found and not self._best(drop, unknown):
            if self._lowers(step.time, drop, alone=True) or self._mix(step) or self._lowers(step.time, drop):
                return True
        if not found and not self._best(drop, unknown) and (crept := self._crept(drop, [*on, *unknown])):
            asked = {load.id for load in self.questions()}
            known = any(crept is load for load in on)
            self._off(crept, step.time)
            return known or {load.id for load in self.questions()} != asked
        if not found and not self._best(drop, unknown) and self._split(step.time, drop, unknown):
            return True
        if not found:
            asked = {load.id for load in self.questions()}
            for load in self._best(drop, unknown):
                load.stop(step.time)
            return {load.id for load in self.questions()} != asked
        for load in found:
            self._off(load, step.time)
        return True

    def _lowers(self, now: float, drop: Watts, alone: bool = False) -> bool:
        """Go on with a lower power of a plate when a part of it goes off. Alone means taught one by one."""
        for plate, whole in self._plates():
            if alone and plate is not whole:
                continue
            if plate.since is None or plate.low is not None:
                continue
            near = [(away, x) for x in lower(plate) if (away := distance(drop, _minus(plate.watts, x))) is not None]
            if near:
                plate.low = min(near, key=lambda row: row[0])[1]
                self._lowered[plate.id] = now
                return True
        return False

    def _split(self, now: float, drop: Watts, unknown: list[Load]) -> bool:
        """Find a known appliance in what is left on of an unknown load: the two had switched on together."""
        for load in unknown:
            a, b, c = _minus(load.watts, drop)
            found = self._best((a, b, c), [leaf for leaf in self._leaves() if leaf.since is None])
            if len(found) == 1 and load.since is not None:
                found[0].start(load.since)
                found[0].used = None  # it was not counted from the start
                load.stop(now)
                return True
        return False

    @staticmethod
    def _crept(drop: Watts, loads: list[Load]) -> Load | None:
        """Find the load whose power crept during the run, as that of a compressor does, and learn its fall."""

        def change(load: Load) -> list[float]:
            top = _largest(load.watts)
            if any(w <= 0.1 * top and away > SLACK for w, away in zip(load.watts, map(abs, drop), strict=True)):
                return []
            return [fall / rise for rise, fall in zip(load.watts, drop, strict=True) if rise > 0.1 * top]

        near = []
        for load in loads:
            if load.drop and distance(drop, load.drop) is not None:
                near.append((0.0, load))
            elif (ratios := change(load)) and all(CREEP[0] <= x <= CREEP[1] for x in ratios):
                # All phases creep alike. A single phase says too little: it may be another appliance
                if len(ratios) == 3 and (together := common(ratios, 0.15)) is not None:
                    near.append((abs(together - 1), load))
        if not near:
            return None
        load = min(near, key=lambda pair: pair[0])[1]
        old = load.drop or drop
        load.drop = (old[0] * 0.7 + drop[0] * 0.3, old[1] * 0.7 + drop[1] * 0.3, old[2] * 0.7 + drop[2] * 0.3)
        return load

    @staticmethod
    def _off(load: Load, now: float) -> None:
        if load.twins:
            load.twins -= 1
        else:
            load.stop(now)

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
            if not load.hidden
            and load.total >= self.smallest
            and len(load.runs) >= ASK_TIMES
            and (days(load) >= ASK_DAYS or load.runs[-1][0] - load.runs[0][0] >= ASK_SPREAD)
        ]
        # Two known loads that happened to start together are not a third one
        single = [
            load
            for load in ready
            if len(
                self._best(
                    load.watts,
                    [x for x in (*self._leaves(), *self.findings) if x is not load and len(x.runs) > len(load.runs)],
                )
            )
            != 2
        ]
        return sorted(single, key=lambda load: -load.total * sum(length for _, length in load.runs))

    def strangers(self, now: float) -> list[Load]:
        """Unknown loads that are on, biggest first. One that a thermostat rests stays for a while."""

        def shown(load: Load) -> bool:
            if load.hidden or load.muted or load.total < self.smallest:
                return False
            if load.since is not None:
                return now - load.since >= STAYS or self._rested(load, load.since)
            return self._rested(load, now)

        return sorted(filter(shown, self.findings), key=lambda load: -load.total)

    @staticmethod
    def _rested(load: Load, now: float) -> bool:
        """Whether a load was on a moment ago and long enough."""
        return any(length >= STAYS and now - start - length < PAUSE for start, length in load.runs[-5:])

    def similar(self, watts: Watts, but: str | None = None) -> str | None:
        """Name of an appliance that this one would be mixed up with."""
        twin = self._twin(watts, but)
        return twin.name if twin else None

    def _twin(self, watts: Watts, but: str | None) -> Load | None:
        for a in self.appliances:
            if a.id != but and not a.muted and any(distance(watts, leaf.watts) is not None for leaf in a.leaves):
                return a
        return None

    def mixed(self, load: Load) -> str | None:
        """Name of another appliance that this one or a part of it would be mixed up with."""
        return next((name for leaf in load.leaves if (name := self.similar(leaf.watts, load.id))), None)

    def swap_to(self, load: Load) -> tuple[Load, Load] | None:
        """Return the suggested appliance that may be on instead of this one, and which part of it."""
        if load.since is None or load.parts or (twin := self._twin(load.watts, load.id)) is None:
            return None
        idle = [leaf for leaf in twin.leaves if leaf.since is None]
        near = [(away, leaf) for leaf in idle if (away := distance(load.watts, leaf.watts)) is not None]
        return (twin, min(near, key=lambda row: row[0])[1]) if near else None

    def part_of(self, finding: Load) -> Load | None:
        """Return the appliance with parts during which an unknown load usually runs."""

        def share(load: Load) -> float:
            spans = [(start, start + length) for start, length in load.runs]
            if load.since is not None:
                spans.append((load.since, load.last or load.since))
            starts = [start for start, _ in finding.runs]
            return sum(any(a - PAUSE <= t <= b + PAUSE for a, b in spans) for t in starts) / max(1, len(starts))

        best = max((load for load in self.appliances if load.parts), key=share, default=None)
        return best if best and share(best) >= TOGETHER else None

    def teach(self, name: str, now: float, parts: bool = False, load_id: str | None = None) -> None:
        """Wait for the next rise, or for every part in turn."""
        self.lesson = Lesson(name, now, parts=[] if parts else None, load_id=load_id)

    def go_on(self, now: float) -> bool:
        """Listen for more parts after a break."""
        if self.lesson is None or self.lesson.parts is None:
            return False
        self.lesson.started, self.lesson.familiar = now, False
        return True

    def confirm(self) -> Load | None:
        """Take the rise of the lesson as the named appliance."""
        lesson, self.lesson = self.lesson, None
        if lesson and lesson.parts:
            return self._confirm_parts(lesson, lesson.parts)
        if lesson is None or lesson.watts is None:
            return None
        load = Load(clean(lesson.watts), name=lesson.name, since=lesson.at)
        self._forget_findings(load.watts)
        self.appliances.append(load)
        return load

    def _confirm_parts(self, lesson: Lesson, parts: list[Load]) -> Load:
        for part in parts:
            self._forget_findings(part.watts)
        load = next((a for a in self.appliances if a.id == lesson.load_id), None)
        if load is None:
            load = Load((0.0, 0.0, 0.0), name=lesson.name)
            self.appliances.append(load)
        else:
            load.split()
        load.parts.extend(parts)
        load.follow(self._last or lesson.started)
        return load

    def _forget_findings(self, watts: Watts) -> None:
        self.findings = [f for f in self.findings if distance(watts, f.watts) is None]

    def join(self, load: Load, to: Load) -> bool:
        """Make a finding or an appliance a part of another appliance. Its own energy history is not moved."""
        if load is to or to not in self.appliances:
            return False
        if load in self.findings:
            self.findings.remove(load)
        elif load in self.appliances:
            self.appliances.remove(load)
        else:
            return False
        to.split()
        load.hidden = load.muted = False
        # A note tells about the whole, so it goes to the appliance that takes this in
        to.note = "\n".join(note for note in (to.note, load.note) if note) or None
        load.note = None
        to.parts.extend(load.parts or [load])
        load.kwh = load.run = 0.0
        to.follow(self._last or 0.0)
        return True

    def merge(self, load: Load, to: Load) -> bool:
        """Move the runs of an unknown load to a known appliance, because the user tells that they are the same."""
        if load not in self.findings or to not in self.appliances or to.parts:
            return False
        self.findings.remove(load)
        now = self._last or 0.0
        runs = sorted([*to.runs, *load.runs])[-RUNS_MAX:]
        to.runs = [run for n, run in enumerate(runs) if n >= len(runs) - 30 or now - run[0] < RUNS_KEPT]
        if to.since is None and load.since is not None:
            to.start(load.since)
            to.used = None  # it was not counted from the start
        # It starts with different powers, as a compressor does
        if to.drop is None and _three_phase(to):
            to.drop = load.drop or to.watts
        return True

    def gather(self, name: str, entities: dict[str, float | None], to: Load | None = None) -> Load | None:
        """Add entities, with their power when they do not tell it, to an appliance or to a new one."""
        have = {part.entity for load in self.appliances for part in load.parts}
        parts = [Load((0.0, 0.0, 0.0), entity=e, rated=rated) for e, rated in entities.items() if e not in have]
        if not parts:
            return None
        if to is None:
            to = Load((0.0, 0.0, 0.0), name=name, parts=parts)
            self.appliances.append(to)
        else:
            to.split()
            to.parts.extend(parts)
        now = self._last or 0.0
        self._entities(to, now)
        to.follow(now)
        return to

    def measure(self, load: Load, entity: str) -> None:
        """Take the power of an appliance, or of a part of one, from its own meter instead of recognising it."""
        meter = Load((0.0, 0.0, 0.0), entity=entity)
        whole = self.owner(load)
        if whole is None:
            whole = load
            whole.parts = [meter]
            load.since, load.twins, load.drop, load.low, load.levels = None, 0, None, None, []
        else:
            meter.name = load.name
            whole.parts = [meter if part is load else part for part in whole.parts]
        now = self._last or 0.0
        self._entities(whole, now)
        whole.follow(now)

    def mute(self, load: Load, muted: bool) -> bool:
        """Leave a load in the background, or take it back.

        It still explains its own steps, so that they are not taken for another appliance or asked about again.
        """
        if load not in self.appliances and load not in self.findings:
            return False
        load.muted = load.hidden = muted
        load.run = 0.0
        return True

    @property
    def background(self) -> list[Load]:
        """What the user has left in the background."""
        return [load for load in (*self.appliances, *self.findings) if load.muted]

    def ran(self, start: float, end: float) -> list[str]:
        """Ids of the taught appliances that ran for at least a minute between two times, the largest use first."""
        found = []
        for load in self.appliances:
            runs = [*load.runs, *([[load.since, end - load.since]] if load.since is not None else [])]
            seconds = sum(max(0.0, min(end, a + length) - max(start, a)) for a, length in runs)
            if seconds >= 60 and not load.muted:
                size = load.total or sum(part.rated or part.total for part in load.parts)
                found.append((seconds * size, load.id))
        return [load_id for _, load_id in sorted(found, reverse=True)]

    def owner(self, part: Load) -> Load | None:
        """Return the appliance that this is a part of."""
        return next((a for a in self.appliances if any(p is part for p in a.parts)), None)

    def name(self, finding_id: str, name: str) -> Load | None:
        """Turn a finding into an appliance."""
        load = next((f for f in self.findings if f.id == finding_id), None)
        if load is not None:
            self.findings.remove(load)
            load.name, load.hidden, load.muted = name, False, False
            load.used = None  # findings are not counted
            self.appliances.append(load)
        return load

    def find(self, load_id: str) -> Load | None:
        """Return an appliance, a part of one or a finding."""
        parts = [part for load in self.appliances for part in load.parts]
        return next((load for load in (*self.appliances, *parts, *self.findings) if load.id == load_id), None)

    def wrong(self, load: Load) -> None:
        """Mark an appliance as not being on after all, and take back what this run added."""
        if load.since is not None:
            load.kwh = max(0.0, load.kwh - load.run)
            load.run = 0.0
            for one in (load, *load.leaves):
                one.since, one.twins = None, 0

    def swap(self, load: Load, to: Load) -> bool:
        """Move the run that goes on, with its energy, to the suggested appliance. Earlier runs stay."""
        found = self.swap_to(load)
        if found is None or found[0] is not to or load.since is None:
            return False
        whole, leaf = found
        since, kwh = load.since, load.run
        load.kwh, load.run = max(0.0, load.kwh - kwh), 0.0
        load.since, load.twins, load.low = None, 0, None
        if (kept := self._rows.get(load.id)) and kept[0] == since:
            _, load.watts, load.seen, _ = self._rows.pop(load.id)  # this run did not tell of its power
        leaf.start(since)
        whole.follow(self._last or since)
        whole.kwh, whole.run = whole.kwh + kwh, whole.run + kwh
        whole.count(kwh, since)
        if self._fresh:
            step, on = self._fresh
            self._fresh = (step, [leaf if one is load else one for one in on])
        return True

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
        for load, row in zip(self.appliances, data.get("appliances", []), strict=True):
            if "used" not in row and load.parts and not load.leaves:
                # An older version did not count the energy of a run, and what is always on would never tell it
                load.stop(data.get("saved") or now)
                for part in load.parts:
                    part.since = None
        for load in self.appliances:
            self._not_its_pulses(load)  # what an older version took for a kettle
        if now - (data.get("saved") or 0) > 600:
            parts = [part for load in self.appliances for part in load.parts]
            for load in (*self.appliances, *parts, *self.findings):
                load.since, load.twins = None, 0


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
    day = len({h // 6 for h in hours}) >= 3  # around the clock
    if phases == 3 and day and 8 <= typical <= 180 and load.total < 9000:
        return "pump"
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
