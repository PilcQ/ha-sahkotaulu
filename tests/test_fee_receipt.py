"""The power fee on the receipt."""

from datetime import date, datetime
from zoneinfo import ZoneInfo

import pytest
from homeassistant.util import dt as dt_util

from custom_components.sahkotaulu.fee_receipt import for_card, other_price, whole_months
from custom_components.sahkotaulu.power_fee import Hour
from custom_components.sahkotaulu.receipt import summarize

from .test_receipt import Store, rows

HELSINKI = ZoneInfo("Europe/Helsinki")
OLD = {
    "transfer_type": "general",
    "transfer_company": "Verkko",
    "transfer_price": 4.0,
    "transfer_month": 20.0,
    "electricity_tax": 2.0,
    "main_fuse": 25,
}
FEE = OLD | {"power_fee_enabled": True, "power_fee_price": 3.0, "power_fee_rule": "top_1_monthly", "power_fee_night": 100}
CHEAP = {"transfer_type": "general", "transfer_listed": False, "transfer_price": 3.0, "transfer_month": 10.0}


@pytest.fixture(autouse=True)
async def _time(hass, freezer):
    await hass.config.async_set_time_zone("Europe/Helsinki")
    freezer.move_to("2027-03-20 12:00:00+02:00")


def at(month, day=1, hour=0, year=2027):
    return datetime(year, month, day, hour, tzinfo=HELSINKI).timestamp()


def one(month, day, kw, year=2027):
    return Hour(int(at(month, day, 12, year)), kw)


def months(first, last):
    """Whole months from the first one to before the last one."""
    return whole_months(at(first), at(last), dt_util.utcnow().timestamp())


def test_only_whole_months_that_have_begun():
    assert [m.key for m in months(1, 12)] == ["2027-01", "2027-02", "2027-03"]
    now = dt_util.utcnow().timestamp()
    assert whole_months(at(2, 3), at(2, 10), now) == [] and whole_months(at(2, 3), at(2, 4), now) == []
    assert [m.key for m in whole_months(at(2, 3), at(4), now)] == ["2027-03"]


def test_nothing_when_the_fee_is_off():
    assert for_card(OLD, [one(2, 3, 12)], months(1, 12), 5.0, None) is None
    assert for_card({}, [one(2, 3, 12)], months(1, 12), 5.0, None) is None


def test_a_year_with_months_without_data():
    found = for_card(FEE, [one(1, 3, 10), one(3, 3, 7)], months(1, 12), 0, None)
    assert [(row["at"] / 1000, row["fee"]) for row in found["months"]] == [(at(1), 6), (at(3), 0)]
    assert found["months"][0]["billable_kw"] == 2 and "shadow" not in found


def test_contract_that_changes_in_the_month():
    """The hours before the change belong to the old contract, and the fee is for the days of the new one."""
    past = {"company": "Verkko", "contract": "night", "month": 5.0, "price": 4.0, "low": 2.0, "tax": 2.0, "fuse": 25}
    options = FEE | {"contract_history": {"move": [{**past, "until": "2027-02-15"}]}}
    found = for_card(options, [one(2, 3, 20), one(2, 20, 10)], months(2, 3), 0, None)
    assert [row["fee"] for row in found["months"]] == [3.0] and found["months"][0]["peak_kw"] == 10
    assert for_card(options, [one(1, 3, 20)], months(1, 2), 0, None) is None


def test_new_price_keeps_the_hours_of_the_month():
    past = {"company": "Verkko", "contract": "general", "month": 5.0, "price": 4.0, "low": 0, "tax": 2.0, "fuse": 25}
    power = {"price": 1.0, "threshold": 8.0, "rule": "top_1_monthly", "night": 1.0}
    options = FEE | {"contract_history": {"move": [{**past, "power": power, "until": "2027-02-15"}]}}
    found = for_card(options, [one(2, 3, 10)], months(2, 3), 0, None)
    assert [row["fee"] for row in found["months"]] == [1.0, 3.0]


def test_simulation_is_apart():
    options = OLD | {"shadow_calculation_enabled": True, "shadow_price": 2.0}
    found = for_card(options, [one(2, 3, 10)], months(2, 3), 0, None)
    assert list(found) == ["shadow"] and found["shadow"][0]["fee"] == 4


@pytest.mark.parametrize(("price", "difference"), [(3.0, -17.2), (30.0, 7.1)])
def test_comparison(price, difference):
    """An alternative that is cheaper, and one that is dearer. Both are for the same energy."""
    options = FEE | {"comparison": CHEAP | {"transfer_price": price}}
    (month,) = months(2, 3)
    start = dt_util.utc_from_timestamp(month.start)
    store = Store(
        {"main": rows(start, 100, change=1.0), "price": rows(start, 100, mean=0.1), "move": rows(start, 90, mean=0.04)}
    )
    ends = dt_util.utc_from_timestamp(month.end)
    sums = summarize(store, [start, ends], dt_util.utcnow(), "main", "price", "move", [], (), other_price(options, month))
    assert sums["other"] == pytest.approx(90 * price / 100)
    found = for_card(options, [one(2, 3, 10.1)], [month], 90 * 0.04, sums["other"])
    assert found["comparison"] == {"kind": "general", "power": False, "difference": pytest.approx(difference, abs=0.011)}


def test_no_comparison_with_two_contracts():
    past = {"company": "Verkko", "contract": "night", "month": 5.0, "price": 4.0, "until": date(2027, 2, 15).isoformat()}
    options = FEE | {"comparison": CHEAP, "contract_history": {"move": [past]}}
    assert other_price(options, months(2, 3)[0]) is None and other_price(options, None) is None
    assert other_price(FEE, months(2, 3)[0]) is None
