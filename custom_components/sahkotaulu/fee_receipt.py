"""The power fee of past months for the receipt, and what another product would have cost."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

from homeassistant.util import dt as dt_util

from .contracts import TRANSFER, Period, Term, as_power_fee, comparison, shadow_fee, timeline
from .power_fee import Hour, PowerFee, billing_peak, month_of, monthly_fee, months_back
from .price import Transfer


@dataclass(frozen=True, slots=True)
class Month:
    """A calendar month in Unix time."""

    key: str
    start: float
    end: float

    @property
    def last_day(self) -> date:
        """Return the last day of the month, or today in the running month."""
        ends = dt_util.as_local(dt_util.utc_from_timestamp(self.end)).date() - timedelta(days=1)
        return min(ends, dt_util.now().date())


def _begins(month: str) -> float:
    return dt_util.start_of_local_day(date.fromisoformat(f"{month}-01")).timestamp()


def whole_months(start: float, end: float, now: float) -> list[Month]:
    """Return the months that are wholly between two moments and have begun. A day and a week have none."""
    found, key = [], month_of(start)
    while (begins := _begins(key)) <= now and (ends := _begins(months_back(key, -1))) <= end:
        if begins >= start:
            found.append(Month(key, begins, ends))
        key = months_back(key, -1)
    return found


def _row(month: Month, fee: PowerFee, hours: list[Hour], share: float = 1.0) -> dict[str, Any]:
    peak = billing_peak(fee, hours, month.key)
    return {
        "at": round(month.start * 1000),
        "fee": round(monthly_fee(fee, hours, month.key) * share, 2),
        "peak_kw": round(peak, 2),
        "billable_kw": round(max(0.0, peak - fee.threshold), 2),
        "price": fee.price,
        "threshold_kw": fee.threshold,
    }


def _inside(periods: list[Period], month: Month) -> list[tuple[Term | None, float, float]]:
    """Return the contracts of a month with their time in it."""
    found = []
    for n, period in enumerate(periods):
        begins = max(month.start, period.begins or 0)
        ends = min(month.end, (periods[n + 1].begins or 0) if n + 1 < len(periods) else month.end)
        if begins < ends:
            found.append((period.term, begins, ends))
    return found


def _fees(periods: list[Period], month: Month, hours: list[Hour]) -> list[dict[str, Any]]:
    """Return the fee of each contract of a month. Two contracts share a month by their days."""
    rows = []
    inside = _inside(periods, month)
    for term, begins, ends in inside:
        fee = as_power_fee(term.get("power")) if term else None
        if fee is None or term is None:
            continue
        # A new price of the same product does not start the month again, but another contract does
        others = [
            (a, b)
            for other, a, b in inside
            if other is None or (other.get("company"), other["contract"]) != (term.get("company"), term["contract"])
        ]
        own = [hour for hour in hours if not any(a <= hour.start < b for a, b in others)]
        rows.append(_row(month, fee, own, (ends - begins) / (month.end - month.start)))
    return rows


def other_price(options: Mapping[str, Any], month: Month | None) -> Callable[[float], float] | None:
    """Return the prices of the product to compare with, in whole currency units. Only a month is compared."""
    if month is None or not (term := comparison(options, month.last_day)):
        return None
    if len(_inside(timeline(options, TRANSFER), month)) != 1:
        return None  # two contracts in the month, so there is no one product to compare with
    return Transfer(term["contract"], term["price"] / 100, term["low"] / 100).at


def for_card(
    options: Mapping[str, Any],
    hours: Iterable[Hour],
    months: list[Month],
    moved: float,
    other: float | None,
) -> dict[str, Any] | None:
    """Return the power fees of the months. Nothing when neither a fee, a simulation nor a comparison is in use.

    The cost of the transferred energy is given with the present product and with the other one.
    """
    hours, periods = list(hours), timeline(options, TRANSFER)
    known = {month_of(hour.start) for hour in hours}
    measured = [month for month in months if month.key in known]
    fees = [row for month in measured for row in _fees(periods, month, hours)]
    simulated = [
        _row(month, fee, hours)
        for month in measured
        if not any(term and term.get("power") for term, _, _ in _inside(periods, month))
        and (fee := shadow_fee(options, month.last_day))
    ]
    result: dict[str, Any] = {}
    if fees:
        result["months"] = fees
    if simulated:
        result["shadow"] = simulated
    if other is not None and len(months) == 1:
        month = months[0]
        now, then = _inside(periods, month)[0][0], comparison(options, month.last_day)
        fee = as_power_fee(then.get("power")) if then else None
        if now and then and not (month.key not in known and (fee or now.get("power"))):
            before = moved + now.get("month", 0) + sum(row["fee"] for row in fees)
            after = other + then["month"] + (monthly_fee(fee, hours, month.key) if fee else 0)
            result["comparison"] = {
                "kind": then["contract"],
                "power": fee is not None,
                "difference": round(after - before, 2),
            }
    return result or None
