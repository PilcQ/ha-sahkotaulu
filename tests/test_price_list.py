"""The price file and its daily fetch."""

import asyncio
import copy
import json
from datetime import date, timedelta
from pathlib import Path

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_fire_time_changed

from custom_components.sahkotaulu import transfer_tariffs as tariffs
from custom_components.sahkotaulu.const import FINNISH_COMPANIES
from custom_components.sahkotaulu.contracts import present
from custom_components.sahkotaulu.price import parse_transfer
from custom_components.sahkotaulu.price_list import EVERY, URL

FILE = json.loads((Path(tariffs.__file__).parent / "transfer_prices.json").read_text())
VANTAA = "Vantaan Energia Sähköverkot Oy"
TODAY = date(2027, 1, 10)
LISTED = {"transfer_type": "general", "transfer_company": VANTAA, "transfer_listed": True}
UNKNOWN = {"transfer_company": "Oma Verkko Oy", "transfer_listed": False}
KEY = "sahkotaulu_transfer_prices"


def changed(high=3.5, checked="2027-01-05", **more):
    """Return the file with a new price for one company."""
    data = copy.deepcopy(FILE)
    company = data["companies"][VANTAA]
    company["checked"] = checked
    company["products"]["general"].append({"start": "2027-01-02", "high": high, "low": 0, "fees": {"63": 6.5}} | more)
    return data


def read(data):
    return tariffs.parse(json.dumps(data), TODAY)


def high():
    return tariffs.find_tariffs(VANTAA, "general", 25, TODAY)[0].high


def test_file_is_whole():
    """Nothing of the file that comes with the integration may be dropped."""
    assert set(tariffs.BUNDLED.companies) == set(FILE["companies"]) <= set(FINNISH_COMPANIES)
    assert tariffs.parse(json.dumps(FILE), dt_util.now().date()).companies.keys() == FILE["companies"].keys()


@pytest.mark.parametrize(
    "broken",
    [
        {"high": 35},
        {"high": 0},
        {"high": "abc"},
        {"high": float("nan")},
        {"low": 1},
        {"fees": {}},
        {"fees": {"25": 9, "35": 8}},
        {"fees": {"63": 999}},
        {"start": "2026-01-01"},
        {"power": {"price": 2, "threshold": 8, "rule": "top_1_monthly", "night": 1}},
        {"checked": "2030-01-01"},
    ],
)
def test_impossible_prices_leave_only_their_company_out(broken):
    found = read(changed(**broken))
    assert VANTAA not in found.companies and len(found.companies) == len(FILE["companies"]) - 1
    assert tariffs.merge(tariffs.BUNDLED, found).companies == tariffs.BUNDLED.companies


@pytest.mark.parametrize("data", [[], {}, FILE | {"schema": 2}, FILE | {"electricity_tax": []}, FILE | {"companies": 3}])
def test_other_files_are_refused(data):
    with pytest.raises(ValueError):
        read(data)


def test_later_check_wins():
    new, old = read(changed()), read(changed(3.1, "2026-12-01"))
    assert tariffs.merge(tariffs.BUNDLED, new).companies[VANTAA] == new.companies[VANTAA]
    assert tariffs.merge(tariffs.BUNDLED, old).companies[VANTAA] == tariffs.BUNDLED.companies[VANTAA]
    del new.companies[VANTAA]
    assert VANTAA in tariffs.merge(tariffs.BUNDLED, new).companies


async def test_new_tax_begins_on_its_day(hass, freezer):
    await hass.config.async_set_time_zone("Europe/Helsinki")
    freezer.move_to("2027-01-10 10:00:00+00:00")
    tariffs.use(read(FILE | {"electricity_tax": [*FILE["electricity_tax"], {"start": "2027-02-01", "price": 3.5}]}))
    transfer = parse_transfer(LISTED)
    days = [dt_util.as_utc(dt_util.start_of_local_day(date(2027, month, 1))).timestamp() for month in (1, 2)]
    assert [round(transfer.in_force(day).tax, 6) for day in days] == [0.0292, 0.035]
    assert [(period.start, period.term["tax"]) for period in present(LISTED, "transfer")][-1] == (date(2027, 2, 1), 3.5)


async def settle(hass):
    """Wait for the fetch and the reload after it. The live readings never end, so all tasks cannot be waited for."""
    for _ in range(3):
        await hass.async_block_till_done()
        # The first fetch and the daily one
        names = ("sahkotaulu transfer prices", f"track time interval {EVERY.total_seconds()}")
        tasks = [task for task in asyncio.all_tasks() if task.get_name() in names]
        await asyncio.gather(*tasks, return_exceptions=True)  # a reload cancels the fetch that asked for it


@pytest.fixture
async def meter(hass, reader, entry, freezer):
    """A meter that follows the ready-made prices of a company."""
    freezer.move_to("2027-01-10 10:00:00+00:00")
    hass.config.country = "FI"

    async def start(**options):
        hass.config_entries.async_update_entry(
            entry, options={**entry.options, "price_source": "fixed", "price_fixed": 10, **LISTED, **options}
        )
        await hass.config_entries.async_setup(entry.entry_id)
        await settle(hass)
        assert entry.state is ConfigEntryState.LOADED

    return start


def answer(mock, **what):
    """Change what GitHub answers."""
    mock._mocks = [known for known in mock._mocks if str(known._url) != URL]
    mock.get(URL, **what)


def asked(mock):
    return [call for call in mock.mock_calls if str(call[1]) == URL]


async def next_day(hass, freezer):
    freezer.tick(timedelta(days=1, minutes=1))
    async_fire_time_changed(hass, dt_util.utcnow())
    await settle(hass)


def transfer(hass):
    return hass.states.get("sensor.mittari_transfer_price")


async def test_new_price_is_taken_into_use(hass, reader, entry, meter, freezer, hass_storage):
    answer(reader, text=json.dumps(changed()), headers={"ETag": '"one"'})
    await meter()
    assert high() == 3.5 and float(transfer(hass).state) == 0.035
    assert transfer(hass).attributes["price_checked"] == "2027-01-05"
    assert hass_storage[KEY]["data"]["tag"] == '"one"' and len(asked(reader)) == 1  # not again after the reload
    answer(reader, status=304)
    await next_day(hass, freezer)
    assert asked(reader)[-1][3]["If-None-Match"] == '"one"' and high() == 3.5
    # Only the day of the check moves
    answer(reader, text=json.dumps(changed(checked="2027-01-11")))
    await next_day(hass, freezer)
    assert transfer(hass).attributes["price_checked"] == "2027-01-11"
    assert await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert KEY not in hass_storage


@pytest.mark.parametrize(
    "what", [{"status": 500}, {"exc": TimeoutError()}, {"text": "<html>"}, {"text": "{}"}, {"content": b"\xff"}]
)
async def test_failed_fetch_keeps_the_saved_prices(hass, reader, meter, hass_storage, what):
    hass_storage[KEY] = {"version": 1, "key": KEY, "data": {"tag": "x", "text": json.dumps(changed())}}
    answer(reader, **what)
    await meter()
    assert high() == 3.5 and hass_storage[KEY]["data"]["tag"] == "x"


async def test_broken_saved_prices_are_not_used(hass, reader, meter, hass_storage):
    hass_storage[KEY] = {"version": 1, "key": KEY, "data": {"text": "nothing"}}
    await meter()
    assert high() == 3.3 and "If-None-Match" not in asked(reader)[0][3]


@pytest.mark.parametrize("options", [{"transfer_updates": False}, {**UNKNOWN, "transfer_price": 5}])
async def test_nothing_is_fetched_when_not_wanted(hass, reader, meter, freezer, options):
    await meter(**options)
    await next_day(hass, freezer)
    assert not asked(reader)
    assert ("price_checked" in transfer(hass).attributes) == ("transfer_updates" in options)
