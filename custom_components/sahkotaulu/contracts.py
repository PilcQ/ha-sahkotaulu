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
    CONF_COMPARISON,
    CONF_FIXED_FROM,
    CONF_FIXED_NEXT,
    CONF_FUSE,
    CONF_HISTORY,
    CONF_POWER_FEE,
    CONF_POWER_NIGHT,
    CONF_POWER_PRICE,
    CONF_POWER_RULE,
    CONF_POWER_THRESHOLD,
    CONF_PRICE_ENTITY,
    CONF_PRICE_EXTRA,
    CONF_PRICE_SOURCE,
    CONF_SELLER,
    CONF_SELLER_MONTH,
    CONF_SHADOW,
    CONF_SHADOW_PRICE,
    CONF_TAX,
    CONF_TRANSFER,
    CONF_TRANSFER_LISTED,
    CONF_TRANSFER_LOW,
    CONF_TRANSFER_MONTH,
    CONF_TRANSFER_PRICE,
    DEFAULT_FUSE,
    DEFAULT_SHADOW_PRICE,
    FINNISH_TAX,
    NATIONAL_THRESHOLD,
    PRICE_FIXED,
    PRICE_NONE,
    PRICE_SENSOR,
    TRANSFERS,
)
from .power_fee import PowerFee, Rule, threshold
from .price import FixedPrice
from .transfer_tariffs import Tariff, all_tariffs, find_tariffs

ELECTRICITY = "elec"
TRANSFER = "move"
SIDES = (ELECTRICITY, TRANSFER)
UNTIL = "until"

# What a contract is made of: company, contract, price, low, margin, tax, fuse and power. Prices are in cents, but
# the power fee has its own terms in euros.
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


def _power(fee: PowerFee) -> Term:
    return {"price": fee.price, "threshold": fee.threshold, "rule": str(fee.rule), "night": fee.night_weight}


def _typed_power(options: Mapping[str, Any], fuse: float) -> Term:
    """Return the power fee that the user typed."""
    own = options.get(CONF_POWER_THRESHOLD)
    return _power(
        PowerFee(
            float(options.get(CONF_POWER_PRICE) or 0),
            threshold(None if own is None else float(own), NATIONAL_THRESHOLD, fuse),
            Rule(options.get(CONF_POWER_RULE) or Rule.TOP_1),
            float(options.get(CONF_POWER_NIGHT) or 100) / 100,
        )
    )


def _listed(tariff: Tariff, fuse: float) -> Term:
    """Return the prices of a tariff."""
    term = {"price": tariff.high, "low": tariff.low, "tax": FINNISH_TAX, "month": tariff.month(fuse) or 0}
    if tariff.power:
        listed = tariff.power
        term["power"] = {**_power(listed), "threshold": threshold(None, listed.threshold, fuse)}
    return term


def _typed(options: Mapping[str, Any], fuse: float) -> Term:
    """Return the prices of transfer that the user typed."""
    keys = {"price": CONF_TRANSFER_PRICE, "low": CONF_TRANSFER_LOW, "tax": CONF_TAX, "month": CONF_TRANSFER_MONTH}
    term: Term = {key: float(options.get(name) or 0) for key, name in keys.items()}
    return {**term, "power": _typed_power(options, fuse)} if options.get(CONF_POWER_FEE) else term


def _transfer(options: Mapping[str, Any]) -> list[Period]:
    """Return the present contract of transfer. The price list of a company tells also its changes."""
    if (kind := options.get(CONF_TRANSFER)) not in TRANSFERS:
        return []
    company, fuse = options.get(CONF_COMPANY) or "", float(options.get(CONF_FUSE) or DEFAULT_FUSE)
    term: Term = {"company": company, "contract": kind, "fuse": fuse}
    if options.get(CONF_TRANSFER_LISTED) and (
        tariffs := all_tariffs(company, kind, fuse, bool(options.get(CONF_POWER_FEE)))
    ):
        return [Period(tariff.start if n else None, {**term, **_listed(tariff, fuse)}) for n, tariff in enumerate(tariffs)]
    return [Period(None, {**term, **_typed(options, fuse)})]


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
    # A contract that was added by hand does not tell its prices, so its power fee is not known either
    if "price" in old and "price" in new and old.get("power") != new.get("power"):
        found.append(["power", old.get("power"), new.get("power")])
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
        if what == "power":
            return value["price"] if value else 0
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


def power_fee_at(options: Mapping[str, Any], day: date) -> PowerFee | None:
    """Return the power fee of the contract that is in force on a day."""
    term = in_force(timeline(options, TRANSFER), day)
    return as_power_fee(term.get("power")) if term else None


def as_power_fee(power: Term | None) -> PowerFee | None:
    """Turn the stored terms into a power fee."""
    return PowerFee(power["price"], power["threshold"], Rule(power["rule"]), power["night"]) if power else None


def shadow_fee(options: Mapping[str, Any], day: date) -> PowerFee | None:
    """Return the coming national power fee, when the user wants to see it and the contract has none yet."""
    if not options.get(CONF_SHADOW) or power_fee_at(options, day):
        return None
    price, fuse = options.get(CONF_SHADOW_PRICE, DEFAULT_SHADOW_PRICE), float(options.get(CONF_FUSE) or DEFAULT_FUSE)
    return PowerFee(float(price), threshold(None, NATIONAL_THRESHOLD, fuse), Rule.TOP_1)


def comparison(options: Mapping[str, Any], day: date) -> Term | None:
    """Return the other transfer product that the user wants to compare with, if its prices are known."""
    if not (other := options.get(CONF_COMPARISON)):
        return None
    company, kind = options.get(CONF_COMPANY) or "", other[CONF_TRANSFER]
    fuse, term = float(options.get(CONF_FUSE) or DEFAULT_FUSE), {"company": company, "contract": kind}
    if not other.get(CONF_TRANSFER_LISTED):
        return {**term, **_typed({CONF_TAX: options.get(CONF_TAX), **other}, fuse)}
    if (kind, bool(other.get(CONF_POWER_FEE))) == (options.get(CONF_TRANSFER), bool(options.get(CONF_POWER_FEE))):
        return None  # the user has moved to it
    tariffs = find_tariffs(company, kind, fuse, day, bool(other.get(CONF_POWER_FEE)))
    return {**term, **_listed(tariffs[0], fuse)} if tariffs else None
