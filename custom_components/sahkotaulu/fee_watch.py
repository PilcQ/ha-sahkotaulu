"""The power fee now: what this hour may still use, and what the month costs so far."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime
from typing import Any

from homeassistant.util import dt as dt_util

from .const import CONF_COMPANY, CONF_FUSE, CONF_HOUR_LIMIT, CONF_TRANSFER, DEFAULT_FUSE, DEFAULT_HOUR_LIMIT
from .contracts import power_fee_at, shadow_fee
from .hour import HOUR, KWH, HourTracker
from .peaks import PeakBook
from .power_fee import (
    Hour,
    PowerFee,
    Rule,
    billing_peak,
    ceiling,
    extra_cost,
    is_night,
    month_of,
    monthly_fee,
    months_back,
    weight,
)

QUIET = 600  # seconds from the start of an hour without an alarm, because a short load evens out
MARGIN = 0.15  # kilowatts under the ceiling before the alarm ends
LEAST_LEFT = 30  # seconds. The last moments of an hour would allow endless power
SHOWN_HOURS = 5
PHASE_KILOVOLTS = 0.23


@dataclass(frozen=True, slots=True)
class FeeState:
    """What the entities of the power fee show. Powers are in kilowatts."""

    ceiling: float
    rest: float | None  # what the home may take for the rest of the hour
    change: float | None  # the same compared with the power now
    cut: bool | None
    fee: float
    month_start: datetime
    hour: Mapping[str, Any]
    billing: Mapping[str, Any]


def _first_day(month: str) -> date:
    return date.fromisoformat(f"{month}-01")


class FeeWatch:
    """Follows the running hour against the terms of the power fee."""

    def __init__(self, options: Mapping[str, Any], tracker: HourTracker, peaks: PeakBook) -> None:
        """Start without an alarm."""
        self._options, self._tracker, self._peaks = options, tracker, peaks
        self._fuse = float(options.get(CONF_FUSE) or DEFAULT_FUSE)
        self._limit = float(options.get(CONF_HOUR_LIMIT, DEFAULT_HOUR_LIMIT))
        self._day: date | None = None
        self._terms: tuple[PowerFee | None, bool] = (None, False)
        self._alarm_hour: int | None = None  # the hour in which the alarm is on

    def _fee(self, now: float) -> tuple[PowerFee | None, bool]:
        """Return the terms of today, and whether they are only a simulation."""
        day = dt_util.as_local(dt_util.utc_from_timestamp(now)).date()
        if day != self._day:
            real = power_fee_at(self._options, day)
            self._day, self._terms = day, (real or shadow_fee(self._options, day), real is None)
        return self._terms

    def _cut(self, now: float, forecast: float | None, most: float) -> bool | None:
        """Tell whether something should be switched off."""
        if forecast is None:
            return None
        hour = int(now // HOUR)
        if self._alarm_hour == hour:
            on = forecast > most - MARGIN
        else:
            on = now - hour * HOUR >= QUIET and forecast > most
        self._alarm_hour = hour if on else None
        return on

    def update(self, now: float) -> FeeState | None:
        """Work out everything for a moment. Nothing when today's contract has no fee."""
        fee, simulated = self._fee(now)
        if fee is None:
            return None
        hours, month, start = self._peaks.hours, month_of(now), int(now // HOUR) * HOUR
        most = ceiling(fee, hours, now, self._limit)
        watts, spent = self._tracker.forecast(now), self._tracker.spent(now)
        forecast = None if watts is None else watts / 1000
        used = None if spent is None else spent / KWH
        left = max(LEAST_LEFT, start + HOUR - now)
        rest = change = None
        if used is not None and self._tracker.last_power is not None:
            # No more than the main fuse lets through, or the last minutes would allow hundreds of kilowatts
            rest = min(max(0.0, (most - used) * HOUR / left), 3 * self._fuse * PHASE_KILOVOLTS)
            change = round(rest - self._tracker.last_power / 1000, 2)
        cost = monthly_fee(fee, hours, month)
        return FeeState(
            ceiling=round(most, 2),
            rest=None if rest is None else round(rest, 2),
            change=change,
            cut=self._cut(now, forecast, most),
            fee=0.0 if simulated else cost,
            month_start=dt_util.start_of_local_day(_first_day(month)),
            hour=self._hour(fee, now, most, forecast, used, change),
            billing={
                "dso_company": self._options.get(CONF_COMPANY) or None,
                "dso_product": self._options.get(CONF_TRANSFER),
                "power_fee_enabled": not simulated,
                "shadow_mode": simulated,
                "shadow_monthly_fee_eur": cost if simulated else None,
                **_billing(fee, hours, now),
            },
        )

    def _hour(
        self, fee: PowerFee, now: float, most: float, forecast: float | None, used: float | None, change: float | None
    ) -> dict[str, Any]:
        """Return the running hour for the cards."""
        start = int(now // HOUR) * HOUR
        begins, ends = (dt_util.as_local(dt_util.utc_from_timestamp(at)) for at in (start, start + HOUR))
        hours, share = self._peaks.hours, weight(fee, now)
        over = forecast is not None and forecast > most
        status = None if forecast is None or used is None else "new_peak" if used > most else "warning" if over else "ok"

        def dearer(kw: float | None) -> float | None:
            return None if kw is None else extra_cost(fee, hours, Hour(start, kw))

        return {
            "hour_window_label": f"{begins:%H:%M}–{ends:%H:%M}",
            "accumulated_kwh": None if used is None else round(used, 3),
            "forecast_real_kw": None if forecast is None else round(forecast, 2),
            "forecast_weighted_kw": None if forecast is None else round(forecast * share, 2),
            "elapsed_minutes": int((now - start) // 60),
            "remaining_minutes": 60 - int((now - start) // 60),
            "threshold_kw": fee.threshold,
            "active_billing_ceiling_kw": round(max(fee.threshold, billing_peak(fee, hours, month_of(now))), 2),
            "active_real_ceiling_kw": round(most, 2),
            "night_discount_active": share < 1,
            "night_weight": fee.night_weight,
            "status_level": status,
            "required_reduction_kw": max(0.0, -change) if over and change is not None else 0.0,
            "forecast_extra_cost_eur": dearer(forecast),
            "locked_extra_cost_eur": dearer(used),
        }


def _billing(fee: PowerFee, hours: list[Hour], now: float) -> dict[str, Any]:
    """Return what the fee of the month is made of."""
    month, rolling = month_of(now), fee.rule is Rule.ROLLING_12
    first = months_back(month, 11) if rolling else month
    peak = billing_peak(fee, hours, month)
    highest = sorted(
        (hour for hour in hours if first <= month_of(hour.start) <= month),
        key=lambda hour: (-hour.kw * weight(fee, hour.start), -hour.start),
    )
    window: dict[str, Any] = {}
    if rolling and highest:
        origin = month_of(highest[0].start)
        leaves = months_back(origin, -12)
        window = {
            "month_peaks": [
                [key, round(max(kws), 2)]
                for key in (months_back(month, n) for n in range(11, -1, -1))
                if (kws := [hour.kw * weight(fee, hour.start) for hour in hours if month_of(hour.start) == key])
            ],
            "rolling_peak_month": origin,
            "peak_expires_date": _first_day(leaves).isoformat(),
            "expires_in_days": (_first_day(leaves) - dt_util.as_local(dt_util.utc_from_timestamp(now)).date()).days,
            "next_highest_peak_kw": round(billing_peak(fee, hours, leaves), 2),
        }
    return {
        "aggregation_rule": str(fee.rule),
        "unit_price_eur_kw": fee.price,
        "billing_peak_kw": round(peak, 2),
        "billable_kw": round(max(0.0, peak - fee.threshold), 2),
        "top_hours": [
            {
                "hour_start": dt_util.as_local(dt_util.utc_from_timestamp(hour.start)).isoformat(),
                "raw_kw": round(hour.kw, 2),
                "weighted_kw": round(hour.kw * weight(fee, hour.start), 2),
                "night_weighted": fee.night_weight < 1 and is_night(hour.start),
                "estimated": hour.estimated,
            }
            for hour in highest[:SHOWN_HOURS]
        ],
        **window,
    }
