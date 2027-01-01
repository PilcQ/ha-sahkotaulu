"""The storage of the highest hours."""

from datetime import datetime, timedelta
from unittest.mock import patch
from zoneinfo import ZoneInfo

import pytest
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_fire_time_changed

from custom_components.sahkotaulu.models import Reading
from custom_components.sahkotaulu.peaks import KEEP_HOURS, PeakBook
from custom_components.sahkotaulu.power_fee import Hour, is_night

from .test_integration import setup, state

HELSINKI = ZoneInfo("Europe/Helsinki")
NOON = datetime(2027, 1, 12, 12, tzinfo=HELSINKI)


@pytest.fixture(autouse=True)
async def _clock(hass, freezer):
    await hass.config.async_set_time_zone("Europe/Helsinki")
    freezer.move_to(NOON)


def at(day, hour, month=1, year=2027):
    return int(datetime(year, month, day, hour, tzinfo=HELSINKI).timestamp())


async def give(hass, entry, freezer, seconds, watts, step=10):
    """Let readings come for a while."""
    for _ in range(0, seconds, step):
        freezer.tick(step)
        entry.runtime_data._on_reading(Reading(power=watts))


async def test_highest_hours_of_day_and_night_are_kept(hass, entry, freezer):
    book = PeakBook(hass, entry, None)
    book.add(*(Hour(at(day, hour), day + hour / 100) for day in range(1, 11) for hour in (2, 12)))
    assert len(book.hours) == 2 * KEEP_HOURS
    assert {round(hour.kw) for hour in book.hours} == {6, 7, 8, 9, 10}
    assert sum(is_night(hour.start) for hour in book.hours) == KEEP_HOURS
    book.add(Hour(at(1, 12, 12, 2024), 20), Hour(at(1, 12, 1, 2025), 5))
    assert [hour.kw for hour in book.hours if hour.start < at(1, 0)] == [5]  # older than 25 months is dropped


async def test_measured_hour_beats_an_estimate(hass, entry):
    book = PeakBook(hass, entry, None)
    book.add(Hour(at(3, 12), 5))
    book.add(Hour(at(3, 12), 9, estimated=True))
    assert book.hours == [Hour(at(3, 12), 5)]
    book.add(Hour(at(4, 12), 9, estimated=True))
    book.add(Hour(at(4, 12), 6))
    assert [hour.kw for hour in book.hours] == [5, 6]


async def test_hours_survive_a_restart(hass, reader, entry, freezer):
    await setup(hass, entry)
    await give(hass, entry, freezer, 3600, 6000)
    await give(hass, entry, freezer, 2520, 7400)
    before = entry.runtime_data.hours.used
    assert [hour.kw for hour in entry.runtime_data.peaks.hours] == [pytest.approx(6, abs=0.05)]
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.runtime_data.hours.used == pytest.approx(before)
    assert [hour.kw for hour in entry.runtime_data.peaks.hours] == [pytest.approx(6, abs=0.05)]


@pytest.mark.parametrize(("active", "least", "most"), [(True, 4, 5), (False, 0, 0)])
async def test_running_hour_is_stored_now_and_then(hass, reader, entry, freezer, active, least, most):
    hass.config_entries.async_update_entry(entry, options={**entry.options, "power_fee_enabled": active})
    await setup(hass, entry)
    writes, write = [], Store._async_handle_write_data

    async def count(self, *args):
        if "power_fee" in self.key:
            writes.append(self.key)
        return await write(self, *args)

    with patch.object(Store, "_async_handle_write_data", count):
        for _ in range(60):
            freezer.tick(10)
            entry.runtime_data._on_reading(Reading(power=3000))
            async_fire_time_changed(hass, dt_util.utcnow())
            await hass.async_block_till_done()
    assert least <= len(writes) <= most


async def test_removed_meter_is_forgotten(hass, reader, entry, hass_storage):
    await setup(hass, entry)
    await entry.runtime_data.peaks.async_save()
    key = f"sahkotaulu_power_fee_{entry.entry_id}"
    assert key in hass_storage
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert key not in hass_storage


async def test_month_can_be_corrected(hass, reader, entry):
    await setup(hass, entry)
    book = entry.runtime_data.peaks
    book.add(Hour(at(3, 12), 12))

    async def reset(month, kw, entry_id=entry.entry_id):
        data = {"config_entry_id": entry_id, "month_key": month, "kw": kw}
        await hass.services.async_call("sahkotaulu", "reset_power_fee_peaks", data, blocking=True)

    await reset("2027-01", 8.4)
    assert [(hour.kw, is_night(hour.start)) for hour in book.hours] == [(8.4, False)]
    await reset("2026-02", 11.2)
    await reset("2027-01", 0)
    assert [hour.kw for hour in book.hours] == [11.2]
    for month in ("2027-02", "2024-12"):
        with pytest.raises(ServiceValidationError) as error:
            await reset(month, 5)
        assert error.value.translation_key == "wrong_month"
    with pytest.raises(ServiceValidationError):
        await reset("2027-01", 5, "missing")


async def test_sold_power_lowers_the_forecast_of_its_quarter(hass, reader, entry, freezer):
    await setup(hass, entry)
    await give(hass, entry, freezer, 30, -2000)
    await hass.async_block_till_done()
    assert float(state(hass, "hour_forecast").state) == pytest.approx(0, abs=1)


async def test_long_silence_is_told_once(hass, reader, entry, freezer, caplog):
    await setup(hass, entry)
    reader.clear_requests()
    reader.get("http://192.0.2.10/meter", status=500)
    for _ in range(4):
        freezer.tick(timedelta(seconds=200))
        await entry.runtime_data.async_refresh()
    assert caplog.text.count("No power reading for 300 seconds") == 1
