"""The rules of the power fee and the netting of the running hour."""

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from homeassistant.util import dt as dt_util

from custom_components.sahkotaulu.hour import HourTracker
from custom_components.sahkotaulu.power_fee import (
    Hour,
    PowerFee,
    Rule,
    billing_peak,
    ceiling,
    extra_cost,
    monthly_fee,
    months_back,
    threshold,
    weight,
)

HELSINKI = ZoneInfo("Europe/Helsinki")
NATIONAL = PowerFee(3.0, 8.0, Rule.TOP_1)
HELEN = PowerFee(1.97, 0, Rule.TOP_3, night_weight=0.8)
LAHTI = PowerFee(1.13, 0, Rule.ROLLING_12)
H = 1_800_000_000 // 3600 * 3600


@pytest.fixture(autouse=True)
def _zone():
    before = dt_util.get_default_time_zone()
    dt_util.set_default_time_zone(HELSINKI)
    yield
    dt_util.set_default_time_zone(before)


def at(month, day, hour, year=2027):
    return int(datetime(year, month, day, hour, tzinfo=HELSINKI).timestamp())


def hours(*powers, month=1):
    return [Hour(at(month, day, 12), kw) for day, kw in enumerate(powers, 2)]


def run(tracker, *parts, start=H):
    """Give each power for so many seconds, every 10 seconds."""
    for seconds, watts in parts:
        for now in range(start, start + seconds, 10):
            tracker.add(now, watts)
        start += seconds
    tracker.add(start, parts[-1][1])


def test_peak_raises_the_ceiling_and_the_fee():
    used = hours(5, 10.8)
    assert ceiling(NATIONAL, used, at(1, 20, 12), 8) == 10.8
    assert monthly_fee(NATIONAL, used, "2027-01") == 8.40
    assert monthly_fee(NATIONAL, hours(7.9), "2027-01") == 0
    assert ceiling(NATIONAL, used, at(2, 1, 12), 8) == 8  # a new month begins from the threshold


def test_third_highest_rises_with_any_hour_above_it():
    used, new = hours(10, 7, 3), Hour(at(1, 20, 12), 9)
    assert billing_peak(HELEN, used, "2027-01") == 3
    assert billing_peak(HELEN, [*used, new], "2027-01") == 7
    assert extra_cost(HELEN, used, new) == round(4 * 1.97, 2)
    assert extra_cost(HELEN, used, Hour(at(1, 20, 12), 3)) == 0
    assert monthly_fee(HELEN, hours(10, 7), "2027-01") == 0


def test_night_counts_less():
    night = [Hour(at(1, day, 23), 10) for day in (2, 3, 4)]
    assert billing_peak(HELEN, night, "2027-01") == 8
    assert ceiling(HELEN, night, at(1, 20, 23), 5) == 10
    assert ceiling(HELEN, night, at(1, 20, 12), 5) == 8
    assert [weight(HELEN, at(1, 20, hour)) for hour in (21, 22, 0, 6, 7)] == [1, 0.8, 0.8, 0.8, 1]


def test_own_limit_keeps_the_start_of_a_month_calm():
    assert ceiling(HELEN, [], at(1, 1, 12), 8) == 8


def test_threshold():
    assert threshold(None, 8, 63) == 8
    assert threshold(None, 8, 80) == 0
    assert threshold(6, 8, 80) == 6
    assert threshold(0, 8, 25) == 0


def test_highest_hour_of_twelve_months_expires():
    used = [Hour(at(2, 14, 18, 2026), 11.2), Hour(at(12, 5, 18, 2026), 9)]
    assert billing_peak(LAHTI, used, "2027-01") == 11.2
    assert billing_peak(LAHTI, used, "2027-02") == 9
    assert months_back("2027-01", 11) == "2026-02" and months_back("2027-01", 1) == "2026-12"


def test_month_changes_at_local_midnight():
    late = [Hour(at(1, 31, 23), 9)]
    assert billing_peak(NATIONAL, late, "2027-01") == 9 and billing_peak(NATIONAL, late, "2027-02") == 0


def test_sold_energy_lowers_only_its_own_quarter():
    t = HourTracker()
    run(t, (900, 4000), (900, -4000), (1800, 0), (10, 0))
    assert t.pop_finished() == [(H, pytest.approx(1000))]
    t = HourTracker()
    run(t, (450, 4000), (450, -4000), (2700, 0), (10, 0))
    assert t.pop_finished() == [(H, pytest.approx(0))]


def test_forecast_nets_the_running_quarter_only():
    t = HourTracker()
    run(t, (900, 4000), (450, -4000))
    assert t.forecast(H + 1350) == pytest.approx(1000)
    run(t, (10, 2000), start=H + 1360)
    assert t.forecast(H + 1370) == pytest.approx(
        (4000 * 900 + max(0, -4000 * 460 + 2000 * 440) + 2000 * 1800) / 3600, abs=10
    )


def test_load_over_two_hours_is_shared():
    t = HourTracker()
    run(t, (1800, 3000), (3600, 11000), (1800, 3000), (10, 3000))
    assert [round(watts) for _, watts in t.pop_finished()] == [7000, 7000]


@pytest.mark.parametrize(("month", "day"), [(3, 28), (10, 31)])
def test_clock_change(month, day):
    """Each real hour stays its own, also when the clock shows the same hour twice."""
    t, start = HourTracker(), at(month, day, 1)
    run(t, (6 * 3600, 2000), (10, 2000), start=start)
    assert [hour for hour, _ in t.pop_finished()] == [start + n * 3600 for n in range(6)]


def interrupted(before, after, minutes=20, **kwargs):
    t = HourTracker()
    for now in range(H, H + 601, 10):
        t.add(now, 3000, before)
    t.add(H + 600 + minutes * 60, kwargs.get("power", 3000), after)
    for now in range(H + 610 + minutes * 60, H + 3611, 10):
        t.add(now, 3000, after)
    return t.pop_finished()


def test_counters_tell_what_was_used_in_a_break():
    assert interrupted((100.25, None), (102.25, None)) == [(H, pytest.approx((3000 * 2400 + 2 * 3_600_000) / 3600))]
    assert interrupted((100.25, 5.0), (102.25, 7.0)) == [(H, pytest.approx(2000))]


@pytest.mark.parametrize(
    ("before", "after"),
    [
        ((100.0, None), (102.0, None)),  # a coarse counter
        ((100.25, None), (1.25, None)),  # it went down
        ((100.25, None), (9100.25, None)),  # a new meter
        ((None, None), (None, None)),
    ],
)
def test_break_without_good_counters_is_not_a_peak(before, after):
    assert interrupted(before, after) == []


def test_sold_energy_without_a_counter_leaves_the_break_open():
    assert interrupted((100.25, None), (102.25, None), power=-500) == []


def test_break_over_a_change_of_hour_is_not_filled():
    t = HourTracker()
    for now in range(H, H + 3001, 10):
        t.add(now, 3000, (100.25, None))
    t.add(H + 4200, 3000, (109.25, None))
    assert t.pop_finished() == [] and t.measured == 0


def test_stored_hour_goes_on():
    t = HourTracker()
    for now in range(H, H + 2521, 10):
        t.add(now, 7400, (100.25, None))
    again = HourTracker()
    again.restore(t.as_dict(), H + 2620)
    assert again.used == t.used and again.measured == 2520
    again.add(H + 2620, 7400, (100.25 + 7.4 * 100 / 3600, None))
    assert again.average() == pytest.approx(7400) and again.measured == 2620


def test_stored_hour_that_is_over():
    for stopped, count in ((3550, 1), (1800, 0)):
        t = HourTracker()
        for now in range(H, H + stopped + 1, 10):
            t.add(now, 3000)
        again = HourTracker()
        again.restore(t.as_dict(), H + 3900)
        again.seed([(H + 3600 + n * 10, 1000) for n in range(30)], 10, H + 3900)
        assert len(again.pop_finished()) == count
        assert again.measured == 300 and again.average() == 1000


def test_stored_hour_from_the_future_is_dropped():
    t = HourTracker()
    t.add(H + 5000, 3000)
    again = HourTracker()
    again.restore(t.as_dict(), H)
    assert again.hour is None
