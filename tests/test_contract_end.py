"""Tests for the end of the electricity contract."""

from datetime import date

import pytest
from homeassistant.helpers import issue_registry as ir
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_fire_time_changed

from custom_components.sahkotaulu.const import DOMAIN
from custom_components.sahkotaulu.contract_end import days_left

from .test_contracts import FIXED, MOVE, ms, ready  # noqa: F401
from .test_integration import options, state

PAGE = {"price_month": "3", "price_fixed": "8", "price_fixed_margin": "0.9", "price_fixed_other": "0"}


@pytest.fixture(autouse=True)
async def _time(hass, freezer):
    await hass.config.async_set_time_zone("Europe/Helsinki")
    hass.config.country = "FI"
    freezer.move_to("2026-12-20 12:00:00+02:00")


def issue(hass, entry):
    return ir.async_get(hass).async_get_issue(DOMAIN, f"contract_ending_{entry.entry_id}")


def test_days_left():
    assert days_left({"contract_end": "2026-12-25"}, date(2026, 12, 20)) == 5
    assert days_left({"contract_end": "2026-12-15"}, date(2026, 12, 20)) == -5
    assert days_left({"contract_end": None}, date(2026, 12, 20)) is None
    assert days_left({"contract_end": "not a day"}, date(2026, 12, 20)) is None


async def test_end_is_given_shown_and_removed(hass, reader, entry):
    """The date is on the page of the price, the sensor tells it, and an emptied date is removed."""
    await ready(hass, entry)
    r = await options(hass, entry, {"next_step_id": "price"}, {"price_source": "fixed"})
    assert [str(k) for k in r["data_schema"].schema][-2:] == ["contract_end", "contract_remind"]
    r = await hass.config_entries.options.async_configure(
        r["flow_id"], {**PAGE, "contract_end": "2027-03-31", "contract_remind": 60}
    )
    assert r["type"] == "create_entry" and entry.options["contract_end"] == "2027-03-31"
    assert entry.options["contract_remind"] == 60
    await hass.async_block_till_done()
    attributes = state(hass, "price").attributes
    assert attributes["contract_end"] == "2027-03-31" and attributes["contract_days_left"] == 101
    await options(hass, entry, {"next_step_id": "price"}, {"price_source": "fixed"}, PAGE)
    assert entry.options["contract_end"] is None
    await hass.async_block_till_done()
    assert state(hass, "price").attributes["contract_end"] is None


async def test_reminder_comes_a_month_before_and_stays_after_the_end(hass, reader, entry, freezer):
    """Nothing is shown far ahead, and a given new contract or a removed date takes the reminder away."""
    await ready(hass, entry, contract_end="2027-03-31")
    assert issue(hass, entry) is None
    hass.config_entries.async_update_entry(entry, options={**entry.options, "contract_end": "2027-01-15"})
    await hass.async_block_till_done()
    found = issue(hass, entry)
    assert found and found.translation_key == "contract_ending"
    assert found.translation_placeholders["days"] == "26" and found.translation_placeholders["date"] == "2027-01-15"
    # The morning look tells that the contract has ended
    freezer.move_to("2027-01-20 07:05:01+02:00")
    async_fire_time_changed(hass, dt_util.utcnow())
    await hass.async_block_till_done()
    found = issue(hass, entry)
    assert found and found.translation_key == "contract_ended"
    hass.config_entries.async_update_entry(entry, options={**entry.options, "contract_end": None})
    await hass.async_block_till_done()
    assert issue(hass, entry) is None


async def test_no_reminder_when_the_next_contract_is_given(hass, reader, entry):
    """A contract that is coming has already been given."""
    later = {"at": "2027-01-16 00:00:00", "options": {"price_source": "fixed", "price_fixed": 7.0}}
    await ready(hass, entry, contract_end="2027-01-15", next_contract=later)
    assert issue(hass, entry) is None


async def test_reminder_day_is_chosen(hass, reader, entry):
    """The reminder comes as many days before the end as the user chose, 30 if nothing was chosen."""
    await ready(hass, entry, contract_end="2027-02-15")  # 57 days ahead
    assert issue(hass, entry) is None
    hass.config_entries.async_update_entry(entry, options={**entry.options, "contract_remind": 60})
    await hass.async_block_till_done()
    assert issue(hass, entry) and issue(hass, entry).translation_placeholders["days"] == "57"
    hass.config_entries.async_update_entry(entry, options={**entry.options, "contract_remind": None})
    await hass.async_block_till_done()
    assert issue(hass, entry) is None
