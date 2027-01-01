"""Rules of the power fee: which hours are billed, what they cost and how much fits under them."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum

from homeassistant.util import dt as dt_util

NO_THRESHOLD_ABOVE = 63  # amperes. A larger main fuse has no household threshold
NIGHT_ENDS, NIGHT_BEGINS = 7, 22


class Rule(StrEnum):
    """How the billed power is chosen."""

    TOP_1 = "top_1_monthly"
    TOP_3 = "top_3_monthly"  # the third highest hour of the month
    ROLLING_12 = "rolling_12_months_max"  # the highest hour of this month and the 11 before it


@dataclass(frozen=True, slots=True)
class PowerFee:
    """Terms of a power fee: euros for a kilowatt in a month, and the kilowatts that cost nothing."""

    price: float
    threshold: float
    rule: Rule
    night_weight: float = 1.0


@dataclass(frozen=True, slots=True)
class Hour:
    """Average power of an hour in kilowatts, before the night weight. It starts at a Unix time."""

    start: int
    kw: float
    estimated: bool = False


def is_night(start: float) -> bool:
    """Tell whether an hour is at night, 22-7."""
    return not NIGHT_ENDS <= dt_util.as_local(dt_util.utc_from_timestamp(start)).hour < NIGHT_BEGINS


def month_of(start: float) -> str:
    """Return the billing month of an hour, such as 2027-01."""
    return dt_util.as_local(dt_util.utc_from_timestamp(start)).strftime("%Y-%m")


def months_back(month: str, count: int) -> str:
    """Return the month that is so many months earlier."""
    year, number = divmod(int(month[:4]) * 12 + int(month[5:]) - 1 - count, 12)
    return f"{year:04}-{number + 1:02}"


def weight(fee: PowerFee, start: float) -> float:
    """Return the share of the power of an hour that is billed."""
    return fee.night_weight if is_night(start) else 1.0


def threshold(own: float | None, listed: float, fuse: float) -> float:
    """Return the kilowatts without a fee. What the user typed always wins."""
    if own is not None:
        return own
    return 0.0 if fuse > NO_THRESHOLD_ABOVE else listed


def billing_peak(fee: PowerFee, hours: Iterable[Hour], month: str) -> float:
    """Return the power that the month is billed by, before the threshold."""
    first = months_back(month, 11) if fee.rule is Rule.ROLLING_12 else month
    powers = sorted((h.kw * weight(fee, h.start) for h in hours if first <= month_of(h.start) <= month), reverse=True)
    place = 2 if fee.rule is Rule.TOP_3 else 0
    return powers[place] if len(powers) > place else 0.0


def _cost(fee: PowerFee, peak: float) -> float:
    return max(0.0, peak - fee.threshold) * fee.price


def monthly_fee(fee: PowerFee, hours: Iterable[Hour], month: str) -> float:
    """Return the power fee of a month."""
    return round(_cost(fee, billing_peak(fee, hours, month)), 2)


def extra_cost(fee: PowerFee, hours: Iterable[Hour], new: Hour) -> float:
    """Return how much one more hour raises the fee of its month."""
    hours, month = list(hours), month_of(new.start)
    return round(_cost(fee, billing_peak(fee, [*hours, new], month)) - _cost(fee, billing_peak(fee, hours, month)), 2)


def ceiling(fee: PowerFee, hours: Iterable[Hour], now: float, own_limit: float) -> float:
    """Return the real average power that this hour may have.

    At the start of a month without a threshold any use raises the fee, so the user's own limit is always allowed.
    """
    billed = max(fee.threshold, billing_peak(fee, hours, month_of(now)))
    return max(billed / weight(fee, now), own_limit)
