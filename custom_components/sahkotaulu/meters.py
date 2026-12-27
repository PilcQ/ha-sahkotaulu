"""Finds a power meter of Home Assistant that measures the same appliance as a recognised run."""

from __future__ import annotations

from collections import deque
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from itertools import pairwise
from typing import Any

EDGE = 45.0  # seconds between the switching that the home's meter and the appliance's own meter tell
WAIT = 60.0  # how long after a run its other end is looked for
LATE = 900.0  # an older run is not looked at any more
SHORT = 60.0  # shorter runs tell nothing
SURE = 300.0  # one run this long is enough, shorter ones need another like it
KEEP = 12 * 3600.0  # how long the readings of the meters are remembered
STEP = 40.0  # watts that are worth remembering
IDLE_SHARE = 0.2  # a meter of one appliance is almost idle around a run, that of a whole floor is not
CHECKS = 6  # readings that tell whether a meter only repeats the meter of the home


@dataclass(slots=True)
class Match:
    """A run of a recognised load that was also seen in a meter."""

    entity: str
    load: str
    start: float
    length: float
    metered_start: float
    metered_length: float
    watts: float  # what the meter told


class MeterWatch:
    """Compares finished runs with the power meters that are not in use yet."""

    def __init__(self) -> None:
        """Start without readings."""
        self.matches: list[Match] = []
        self.refused: set[tuple[str, str]] = set()  # meter and load that the user said are not the same
        self._seen: dict[str, deque[tuple[float, float]]] = {}
        self._repeats: dict[str, list[int]] = {}
        self._judged: dict[tuple[str, float], None] = {}

    def add(self, now: float, powers: dict[str, float | None], home: Iterable[float]) -> None:
        """Add the readings of the meters, and those of the phases and the whole home."""
        for gone in self._seen.keys() - powers.keys():
            self._seen.pop(gone), self._repeats.pop(gone, None)
        levels = list(home)
        for entity, power in powers.items():
            if power is None:
                self._seen.pop(entity, None)  # what happened in between is not known
                continue
            seen = self._seen.setdefault(entity, deque(maxlen=1500))
            if not seen or abs(seen[-1][1] - power) >= STEP:
                seen.append((now, power))
            while len(seen) > 1 and now - seen[1][0] > KEEP:
                seen.popleft()
            if power >= 100:
                count = self._repeats.setdefault(entity, [0, 0])
                count[0] += any(abs(power - level) <= 20 + 0.03 * power for level in levels)
                count[1] += 1
                if count[1] >= 1000:
                    count[:] = [n // 2 for n in count]

    def check(self, now: float, loads: Iterable[tuple[str, float, list[list[float]]]]) -> bool:
        """Compare the latest runs, given as an id, watts and runs, with the meters. Returns whether one matched."""
        found = False
        for load, watts, runs in loads:
            for start, length in runs[-3:]:
                end = start + length
                if not SHORT <= length or not WAIT <= now - end <= LATE or (load, start) in self._judged:
                    continue
                self._judged[load, start] = None
                for entity in self._seen:
                    if (entity, load) not in self.refused and (
                        match := self._match(entity, load, start, length, watts, now)
                    ):
                        self.matches = [*self.matches, match][-50:]
                        found = True
        while len(self._judged) > 500:
            self._judged.pop(next(iter(self._judged)))
        return found

    def _match(self, entity: str, load: str, start: float, length: float, watts: float, now: float) -> Match | None:
        same, checks = self._repeats.get(entity, (0, 0))
        if checks >= CHECKS and same > checks / 2:
            return None  # another reading of the meter of the home, or of one of its phases
        seen, end = self._seen[entity], start + length
        if not seen or seen[0][0] > start - 1:
            return None
        # How long the meter stayed at each power during the run
        spans = [(max(a, start), min(b, end), power) for (a, power), (b, _) in pairwise([*seen, (now, 0.0)])]
        inside = [(b - a, power) for a, b, power in spans if b > a]
        mean = sum(seconds * power for seconds, power in inside) / length
        if mean < watts / 2:
            return None
        half = mean / 2
        on = [(a, b) for (a, power), (b, _) in pairwise([*seen, (now, 0.0)]) if power >= half and b > start - EDGE]
        if not on or on[0][0] > start + EDGE:
            return None
        first, last = on[0]
        for a, b in on[1:]:
            if a > last:
                break
            last = b
        if abs(first - start) > EDGE or abs(last - end) > EDGE:
            return None
        level = sum(
            (min(b, last) - max(a, first)) * power
            for (a, power), (b, _) in pairwise([*seen, (now, 0.0)])
            if min(b, last) > max(a, first)
        )
        power = level / (last - first)
        before = [p for t, p in seen if t < first][-1:]
        after = [p for t, p in seen if t >= last][:1]
        if any(p > IDLE_SHARE * power for p in (*before, *after)) or abs(power - watts) > 0.1 * watts + 60:
            return None
        return Match(entity, load, start, length, first, last - first, power)

    def best(self, loads: dict[str, float]) -> Match | None:
        """Return the surest match among the present loads, given with their watts."""
        ready = [
            match
            for match in self.matches
            if match.load in loads
            and match.entity in self._seen
            and (match.entity, match.load) not in self.refused
            and (match.length >= SURE or self._times(match) >= 2)
        ]
        return min(ready, key=lambda m: (-self._times(m), abs(m.watts - loads[m.load]), -m.start), default=None)

    def _times(self, match: Match) -> int:
        return len({other.start for other in self.matches if (other.entity, other.load) == (match.entity, match.load)})

    def settle(self, entity: str, load: str, same: bool) -> None:
        """Forget what the user has answered about, also for another sensor that told of the same runs."""
        starts = {m.start for m in self.matches if (m.entity, m.load) == (entity, load)}
        about = [m for m in self.matches if m.entity == entity or (m.load == load and m.start in starts)]
        if not same:
            about = [m for m in about if m.load == load]
            self.refused |= {(m.entity, m.load) for m in about} | {(entity, load)}
        self.matches = [m for m in self.matches if m not in about]

    def as_dict(self) -> dict[str, Any]:
        """Return what is stored."""
        return {"matches": [asdict(match) for match in self.matches], "refused": sorted(map(list, self.refused))}

    def restore(self, data: dict[str, Any]) -> None:
        """Bring back what was stored."""
        self.matches = [Match(**row) for row in data.get("matches", [])]
        self.refused = {(entity, load) for entity, load in data.get("refused", [])}
