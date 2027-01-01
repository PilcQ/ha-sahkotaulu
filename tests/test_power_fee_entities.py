"""The sensors and the alarm of the power fee, with the acceptance scenarios of the specification."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from custom_components.sahkotaulu.hour import HourTracker
from custom_components.sahkotaulu.models import Reading
from custom_components.sahkotaulu.power_fee import Hour

from .test_integration import setup, state

HELSINKI = ZoneInfo("Europe/Helsinki")
KEYS = ("power_ceiling", "power_rest_of_hour", "power_fee")
NATIONAL = {
    "transfer_type": "general",
    "transfer_company": "Verkko",
    "power_fee_enabled": True,
    "power_fee_price": 3.0,
    "power_fee_rule": "top_1_monthly",
    "power_fee_night": 100,
}
HELEN = NATIONAL | {
    "power_fee_price": 1.97,
    "power_fee_threshold": 0,
    "power_fee_rule": "top_3_monthly",
    "power_fee_night": 80,
}
LAHTI = NATIONAL | {"power_fee_price": 1.13, "power_fee_threshold": 0, "power_fee_rule": "rolling_12_months_max"}


def at(day, hour, minute=0, month=1, year=2027, fold=0):
    return datetime(year, month, day, hour, minute, tzinfo=HELSINKI, fold=fold)


def one(day, hour, kw, **more):
    return Hour(int(at(day, hour, **more).timestamp()), kw)


@pytest.fixture
def home(hass, reader, entry, freezer):
    """Start the meter at a moment, with earlier hours."""

    async def start(options, moment, *hours):
        await hass.config.async_set_time_zone("Europe/Helsinki")
        hass.config.country, hass.config.currency = "FI", "EUR"
        freezer.move_to(moment)
        hass.config_entries.async_update_entry(entry, options={**entry.options, **options})
        await setup(hass, entry)
        # Begin from an empty hour, not from the fixture's 9.8 kW
        fresh = HourTracker()
        for name in fresh.as_dict():
            setattr(entry.runtime_data.hours, name, getattr(fresh, name))
        entry.runtime_data.peaks.hours = []
        entry.runtime_data.peaks.add(*hours)

    return start


@pytest.fixture
def give(hass, entry, freezer):
    """Give readings every 10 seconds until a moment. Return whether the alarm was ever on."""

    async def until(moment, kw):
        alarm = False
        while dt_util.utcnow() < moment:
            entry.runtime_data._on_reading(Reading(power=kw * 1000))
            alarm = alarm or cut(hass) == "on"
            freezer.tick(10)
        entry.runtime_data._on_reading(Reading(power=kw * 1000))
        return alarm or cut(hass) == "on"

    return until


def cut(hass):
    return state(hass, "power_fee_cut", "binary_sensor").state


def value(hass, key):
    return float(state(hass, key).state)


def hour(hass):
    return state(hass, "hour_forecast").attributes


async def test_1_short_spike(hass, home, give):
    await home(NATIONAL, at(12, 18))
    assert not await give(at(12, 18, 3), 14)
    assert not await give(at(12, 18, 59), 2)
    assert value(hass, "hour_forecast") == pytest.approx(2600, abs=40)


async def test_2_ceiling_follows_the_peak(hass, home, give):
    await home(NATIONAL, at(12, 18))
    await give(at(12, 19), 10.8)
    assert value(hass, "power_ceiling") == pytest.approx(10.8, abs=0.02)
    assert value(hass, "power_fee") == pytest.approx(8.4, abs=0.05)
    fee = state(hass, "power_fee")
    assert fee.attributes["last_reset"] == at(1, 0).isoformat() and fee.attributes["unit_of_measurement"] == "EUR"
    assert fee.attributes["billable_kw"] == pytest.approx(2.8, abs=0.02)


async def test_3_load_over_two_hours(hass, home, give, entry):
    await home(NATIONAL, at(12, 18))
    await give(at(12, 18, 30), 3)
    await give(at(12, 19, 30), 11)
    await give(at(12, 20), 3)
    assert [h.kw for h in entry.runtime_data.peaks.hours] == [pytest.approx(7, abs=0.05)] * 2
    assert value(hass, "power_fee") == 0


async def test_4_third_highest_and_night(hass, home, give):
    """A night hour of 10 kW is billed as 8, and the fee follows the third highest hour."""
    await home(HELEN, at(12, 22), one(3, 12, 9), one(4, 12, 8.5))
    await give(at(12, 23), 10)
    assert value(hass, "power_fee") == pytest.approx(8 * 1.97, abs=0.05)
    assert value(hass, "power_ceiling") == pytest.approx(10, abs=0.02)
    assert hour(hass)["night_discount_active"] is True
    assert hour(hass)["forecast_weighted_kw"] == pytest.approx(8, abs=0.02)
    top = state(hass, "power_fee").attributes["top_hours"]
    assert [h["night_weighted"] for h in top] == [False, False, True]
    assert "dso_company" in state(hass, "power_fee").attributes


async def test_5_peak_leaves_after_12_months(hass, home, give, freezer):
    await home(LAHTI, at(31, 23, 50), one(14, 18, 11.2, month=2, year=2026), one(3, 12, 9, month=12, year=2026))
    await give(at(31, 23, 59), 1)
    found = state(hass, "power_fee").attributes
    assert value(hass, "power_fee") == pytest.approx(11.2 * 1.13, abs=0.01)
    assert (found["rolling_peak_month"], found["peak_expires_date"], found["expires_in_days"]) == (
        "2026-02",
        "2027-02-01",
        1,
    )
    assert found["next_highest_peak_kw"] == 9
    assert found["month_peaks"] == [["2026-02", 11.2], ["2026-12", 9]]
    await give(at(1, 0, 1, month=2), 1)
    assert value(hass, "power_fee") == pytest.approx(9 * 1.13, abs=0.01)


async def test_6_large_fuse_has_no_threshold(hass, home, give):
    await home(NATIONAL | {"main_fuse": 80}, at(12, 18), one(3, 12, 5))
    await give(at(12, 18, 1), 1)
    assert hour(hass)["threshold_kw"] == 0 and value(hass, "power_fee") == 15


async def test_7_restart_in_the_hour(hass, home, give, entry):
    await home(NATIONAL, at(12, 18), one(3, 12, 9))
    await give(at(12, 18, 42), 7)
    before = hour(hass)["accumulated_kwh"]
    assert before == pytest.approx(4.9, abs=0.01)
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert hour(hass)["accumulated_kwh"] == pytest.approx(before, abs=0.01)
    assert value(hass, "power_fee") == 3


@pytest.mark.parametrize("day", [at(28, 1, month=3), at(31, 1, month=10)])
async def test_8_clock_changes(hass, home, give, entry, day):
    """The hours stay separate when the clock is moved, and the last seconds do not divide by zero."""
    await home(NATIONAL, day)
    start = dt_util.as_utc(day)
    for n in range(5):
        await give(start + timedelta(hours=n + 1) - timedelta(seconds=10), 2 + n)
        assert 0 < value(hass, "power_rest_of_hour") <= 3 * 25 * 0.23
    await give(start + timedelta(hours=5), 6)
    assert sorted(h.kw for h in entry.runtime_data.peaks.hours) == [pytest.approx(2 + n, abs=0.05) for n in range(5)]


async def test_alarm_goes_on_and_off(hass, home, give):
    await home(NATIONAL, at(12, 18))
    assert not await give(at(12, 18, 9), 10)
    assert await give(at(12, 18, 11), 10)
    found = hour(hass)
    assert found["status_level"] == "warning" and found["forecast_extra_cost_eur"] == pytest.approx(6, abs=0.05)
    assert found["required_reduction_kw"] == pytest.approx(10 - value(hass, "power_rest_of_hour"), abs=0.02)
    assert float(state(hass, "power_rest_of_hour").attributes["change_kw"]) == -found["required_reduction_kw"]
    await give(at(12, 18, 12), 7.5)
    assert cut(hass) == "on" or value(hass, "hour_forecast") <= 7850
    await give(at(12, 18, 13), 2)
    assert cut(hass) == "off"
    await give(at(12, 18, 59), 12)
    assert hour(hass)["status_level"] == "new_peak" and hour(hass)["locked_extra_cost_eur"] > 0
    await give(at(12, 19), 12)
    assert cut(hass) == "off"


async def test_month_without_hours_does_not_alarm(hass, home, give):
    """Without a threshold the ceiling would be zero, so the own limit is allowed."""
    await home(HELEN, at(1, 8, month=2))
    assert not await give(at(1, 8, 59, month=2), 5)
    assert value(hass, "power_ceiling") == 8


async def test_new_hour_without_a_reading(hass, home, give, entry, freezer):
    await home(NATIONAL, at(12, 18))
    await give(at(12, 18, 59), 9)
    entry.runtime_data._unschedule_refresh()  # no reading comes from the reader
    freezer.move_to(at(12, 19) + timedelta(milliseconds=600))
    async_fire_time_changed(hass, dt_util.utcnow())
    await hass.async_block_till_done(wait_background_tasks=False)
    assert [h.kw for h in entry.runtime_data.peaks.hours] == [pytest.approx(9, abs=0.01)]
    assert value(hass, "power_ceiling") == pytest.approx(9, abs=0.01)
    assert hour(hass)["hour_window_label"] == "19:00–20:00"
    await give(at(12, 20), 2)
    assert [h.kw for h in entry.runtime_data.peaks.hours][-1] == pytest.approx(2, abs=0.05)


async def test_warning_tells_what_is_coming(hass, home, give):
    await home(NATIONAL, at(12, 18))
    await give(at(12, 18, 20), 12)
    found = state(hass, "power_fee_cut", "binary_sensor")
    assert found.state == "on" and found.attributes["ceiling_kw"] == 8 and found.attributes["simulated"] is False
    assert found.attributes["forecast_kw"] > 11 and found.attributes["extra_cost_eur"] > 0
    assert found.attributes["remaining_minutes"] == 40


async def test_simulation_costs_nothing(hass, home, give):
    await home({"shadow_calculation_enabled": True, "shadow_price": 2}, at(12, 18), one(3, 12, 10))
    await give(at(12, 18, 1), 1)
    found = state(hass, "power_fee").attributes
    assert value(hass, "power_fee") == 0 and found["shadow_monthly_fee_eur"] == 4
    assert found["shadow_mode"] is True and found["power_fee_enabled"] is False


async def test_corrected_month_shows_at_once(hass, home, give, entry):
    await home(NATIONAL, at(12, 18))
    await give(at(12, 18, 1), 1)
    data = {"config_entry_id": entry.entry_id, "month_key": "2027-01", "kw": 10}
    await hass.services.async_call("sahkotaulu", "reset_power_fee_peaks", data, blocking=True)
    assert value(hass, "power_fee") == 6 and value(hass, "power_ceiling") == 10


async def test_no_entities_without_the_fee(hass, home):
    await home({}, at(12, 18))
    assert all(state(hass, key) is None for key in KEYS)
    assert state(hass, "power_fee_cut", "binary_sensor") is None
    assert "threshold_kw" not in hour(hass)


async def test_second_meter_has_its_own(hass, home):
    await home(NATIONAL, at(12, 18))
    hass.states.async_set("sensor.p", "1.5", {"unit_of_measurement": "kW"})
    other = MockConfigEntry(
        domain="sahkotaulu",
        title="Sauna",
        data={"source": "entities", "role": "main", "power": "sensor.p"},
        options={"main_fuse": 25, **HELEN},
    )
    other.add_to_hass(hass)
    await setup(hass, other)
    ids = {
        state(hass, key, uid=uid).entity_id
        for key in KEYS
        for uid in (other.entry_id, "7f2f8c1e-2c6d-4a25-b2b1-6f6a27d5f5de")
    }
    assert len(ids) == 6
