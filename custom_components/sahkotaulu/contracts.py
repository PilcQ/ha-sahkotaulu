"""Contracts of electricity and transfer over time, so that an old receipt shows what was in force then.

The options hold the present contract. An earlier one is kept in their history with the day when the next one began.
"""

from __future__ import annotations

import time
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from typing import Any

from homeassistant.util import dt as dt_util

from .const import (
    CONF_COMPANY,
    CONF_FIXED_FROM,
    CONF_FIXED_NEXT,
    CONF_FUSE,
    CONF_HISTORY,
    CONF_PRICE_ENTITY,
    CONF_PRICE_EXTRA,
    CONF_PRICE_SOURCE,
    CONF_SELLER,
    CONF_SELLER_MONTH,
    CONF_TAX,
    CONF_TRANSFER,
    CONF_TRANSFER_LISTED,
    CONF_TRANSFER_LOW,
    CONF_TRANSFER_MONTH,
    CONF_TRANSFER_PRICE,
    DEFAULT_FUSE,
    FINNISH_TAX,
    PRICE_FIXED,
    PRICE_NONE,
    PRICE_SENSOR,
    TRANSFERS,
)
from .price import FixedPrice
from .transfer_tariffs import all_tariffs

ELECTRICITY = "elec"
TRANSFER = "move"
SIDES = (ELECTRICITY, TRANSFER)
UNTIL = "until"

# What a contract is made of: company, contract, price, low, margin, tax and fuse. Prices are in cents.
Term = dict[str, Any]


@dataclass(frozen=True, slots=True)
class Period:
    """A contract from its first day, or from the beginning. Nothing when there was no contract."""

    start: date | None
    term: Term | None = field(default=None)

    @property
    def begins(self) -> float | None:
        """When the first day begins, as a Unix time."""
        return None if self.start is None else dt_util.start_of_local_day(self.start).timestamp()


def _electricity(options: Mapping[str, Any]) -> list[Period]:
    """Return the present contract of electricity. A fixed price may have a next one, which begins by itself."""
    # Without a choice the user has told nothing about the contract yet
    source = options.get(CONF_PRICE_SOURCE) or (PRICE_SENSOR if options.get(CONF_PRICE_ENTITY) else PRICE_NONE)
    if source == PRICE_NONE:
        return []
    term: Term = {
        "company": options.get(CONF_SELLER) or "",
        "contract": source,
        "month": float(options.get(CONF_SELLER_MONTH) or 0),
    }
    if source != PRICE_FIXED:
        return [Period(None, {**term, "margin": float(options.get(CONF_PRICE_EXTRA) or 0)})]
    fixed = FixedPrice.from_options(options)
    added = fixed.margin + fixed.other
    periods = [Period(None, {**term, "price": round(fixed.energy + added, 4)})]
    if fixed.coming is not None and fixed.day and (day := dt_util.parse_date(fixed.day)):
        periods.append(Period(day, {**term, "price": round(fixed.coming + added, 4)}))
    return periods


def _transfer(options: Mapping[str, Any]) -> list[Period]:
    """Return the present contract of transfer. The price list of a company tells also its changes."""
    if (kind := options.get(CONF_TRANSFER)) not in TRANSFERS:
        return []
    company, fuse = options.get(CONF_COMPANY) or "", float(options.get(CONF_FUSE) or DEFAULT_FUSE)
    term: Term = {"company": company, "contract": kind, "fuse": fuse}
    if options.get(CONF_TRANSFER_LISTED) and (tariffs := all_tariffs(company, kind, fuse)):
        return [
            Period(
                tariff.start if n else None,
                {**term, "price": tariff.high, "low": tariff.low, "tax": FINNISH_TAX, "month": tariff.month(fuse) or 0},
            )
            for n, tariff in enumerate(tariffs)
        ]
    keys = {"price": CONF_TRANSFER_PRICE, "low": CONF_TRANSFER_LOW, "tax": CONF_TAX, "month": CONF_TRANSFER_MONTH}
    return [Period(None, {**term, **{key: float(options.get(name) or 0) for key, name in keys.items()}})]


def present(options: Mapping[str, Any], side: str) -> list[Period]:
    """Return what the present options tell, oldest first."""
    return _electricity(options) if side == ELECTRICITY else _transfer(options)


def in_force(periods: list[Period], day: date) -> Term | None:
    """Return the contract of a day."""
    return next((p.term for p in reversed(periods) if p.start is None or p.start <= day), None)


def history(options: Mapping[str, Any], side: str) -> list[Term]:
    """Return the earlier contracts, oldest first, each with the day when the next one began."""
    return sorted((options.get(CONF_HISTORY) or {}).get(side, ()), key=lambda term: term[UNTIL])


def timeline(options: Mapping[str, Any], side: str) -> list[Period]:
    """Return all contracts, oldest first."""
    periods: list[Period] = []
    start: date | None = None
    for old in history(options, side):
        periods.append(Period(start, {key: value for key, value in old.items() if key != UNTIL}))
        start = date.fromisoformat(old[UNTIL])
    now = present(options, side)
    if start is None:
        return now
    periods.append(Period(start, in_force(now, start)))
    periods.extend(period for period in now if period.start is not None and period.start > start)
    return periods


def compare(old: Term | None, new: Term | None) -> list[list[Any]]:
    """Tell what differs in two contracts as (what, before, after). The most important is the first."""
    if old is None or new is None:
        return []
    same = old["contract"] == new["contract"]
    found: list[list[Any]] = []
    # An empty name has not been told, so filling it in is not a change
    if old.get("company") and new.get("company") and old["company"] != new["company"]:
        found.append(["company", old["company"], new["company"]])
    if not same:
        # Only a fixed price of electricity tells the whole price of the contract
        found.append(
            [
                "contract",
                *([term["contract"], term.get("price") if term["contract"] == PRICE_FIXED else None] for term in (old, new)),
            ]
        )
    for key in ("fuse", "price", "low", "margin", "tax", "month"):
        before, after = old.get(key), new.get(key)
        if before is None or after is None or abs(before - after) < 0.00005:
            continue
        if same or key in ("fuse", "tax", "month"):
            found.append([key, before, after])
    return found


def close(options: Mapping[str, Any], side: str, day: date) -> list[Term]:
    """Return the history with the contract of these options ended on a day."""
    periods = timeline(options, side)
    kept: list[Term] = []
    for n, period in enumerate(periods):
        if period.term is None or (period.start is not None and period.start >= day):
            continue
        following = periods[n + 1].start if n + 1 < len(periods) else None
        until = day if following is None else min(day, following)
        kept.append({**period.term, UNTIL: until.isoformat()})
    return kept


def settle(old: Mapping[str, Any], new: Mapping[str, Any], today: date) -> list[Term]:
    """Return the history of electricity when the contract goes on.

    The settings show a fixed price that has begun as the present one, and the price before it would be forgotten.
    """
    kept = history(old, ELECTRICITY)
    begun = [p for p in timeline(old, ELECTRICITY)[len(kept) :] if p.start is None or p.start <= today]
    after = in_force(present(new, ELECTRICITY), today)
    again = all(new.get(key) == old.get(key) for key in (CONF_FIXED_NEXT, CONF_FIXED_FROM))
    if len(begun) < 2 or again or after is None or after["contract"] != PRICE_FIXED:
        return kept
    before, following = begun[0].term, begun[1].start
    if before is None or following is None:
        return kept
    return [*kept, {**before, "company": after["company"], UNTIL: following.isoformat()}]


def for_receipt(options: Mapping[str, Any], start: float, end: float) -> dict[str, Any]:
    """Return the contracts between two moments and their changes, for the card. Prices are in whole currency units."""

    def whole(what: str, value: Any) -> Any:
        if what == "contract":
            return [value[0], None if value[1] is None else round(value[1] / 100, 6)]
        return round(value / 100, 6) if what in ("price", "low", "margin", "tax") else value

    end = min(end, time.time())
    terms: dict[str, list[dict[str, Any]]] = {}
    changes: list[dict[str, Any]] = []
    for side in SIDES:
        periods = timeline(options, side)
        terms[side] = []
        for n, period in enumerate(periods):
            begins = period.begins
            following = periods[n + 1].begins if n + 1 < len(periods) else None
            if (begins or 0) >= end or (following is not None and following <= start):
                continue
            at = None if begins is None else round(begins * 1000)
            if period.term is None:
                terms[side].append({"from": at})
            else:
                keys = ("company", "month", "tax")
                terms[side].append({"from": at, **{k: whole(k, period.term[k]) for k in keys if k in period.term}})
            if n and begins is not None and begins >= start:
                parts = compare(periods[n - 1].term, period.term)
                if parts:
                    shown = [[what, whole(what, a), whole(what, b)] for what, a, b in parts]
                    changes.append({"at": at, "side": side, "parts": shown})
    return {"terms": terms, "changes": sorted(changes, key=lambda change: change["at"])}


def tax_at(options: Mapping[str, Any]) -> list[tuple[float, float]]:
    """Return the electricity tax in whole currency units from each start on, oldest first."""
    return [(p.begins or 0.0, (p.term or {}).get("tax", 0) / 100) for p in timeline(options, TRANSFER)]
