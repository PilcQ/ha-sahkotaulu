"""Tests for a contract of electricity that is given before it begins."""

import pytest
from homeassistant.components.persistent_notification import _async_get_or_create_notifications as notes
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_fire_time_changed

from .test_contracts import FIXED, MOVE, _time, ms, ready, receipt  # noqa: F401
from .test_integration import options, setup, state

AT = "2027-01-01 00:00:00"
START = ({"next_step_id": "coming"}, {"at": AT, "price_source": "fixed", "price_seller": "Uusi"})
PRICE = {"price_month": "4", "price_fixed": "7", "price_fixed_margin": "0.5", "price_fixed_other": "0"}
SPOT = {"spot_first": "cozify", "spot_backup": "porssisahko", "price_extra": 0.4}


def suggested(result):
    return {str(k): (k.description or {}).get("suggested_value") for k in result["data_schema"].schema}


async def go(hass, freezer, moment):
    freezer.move_to(moment)
    async_fire_time_changed(hass, dt_util.utcnow())
    await hass.async_block_till_done()


async def test_contract_begins_by_itself(hass, reader, entry, freezer):
    """The present contract goes on until the moment. Then the price, the company and the monthly fee change."""
    hass.config.language = "fi"
    await ready(hass, entry)
    r = await options(hass, entry, *START, PRICE)
    assert r["step_id"] == "coming_check"
    assert r["description_placeholders"] == {
        "begins": "1.1.2027 klo 0.00",
        "ends": "31.12.2026 klo 24",
        "company_now": "Vanha",
        "price_now": "Kiinteä 8,90 c/kWh",
        "month_now": "3,00 €",
        "company_new": "Uusi",
        "price_new": "Kiinteä 7,50 c/kWh",
        "month_new": "4,00 €",
    }
    assert "next_contract" not in entry.options
    await hass.config_entries.options.async_configure(r["flow_id"], {})
    await hass.async_block_till_done()
    price = state(hass, "price")
    assert float(price.state) == pytest.approx(0.149) and price.attributes["company"] == "Vanha"
    begins = ms("2027-01-01")
    assert price.attributes["next_contract"] == {
        "from": begins,
        "company": "Uusi",
        "origin": "fixed",
        "price": 0.075,
        "margin": 0.0,
        "month_fee": 4.0,
    }
    assert price.attributes["next_price"] == {"from": begins, "price": pytest.approx(0.135)}
    assert receipt(entry, "2026-12-01", "2027-02-01")["changes"] == []

    await go(hass, freezer, "2026-12-31 23:59:01.600+02:00")
    price = state(hass, "price")
    assert price.attributes["company"] == "Vanha"
    assert [p for _, p in price.attributes["slots"]] == pytest.approx([0.149] * 24 + [0.135] * 24)

    await go(hass, freezer, "2027-01-01 00:00:01.600+02:00")
    price = state(hass, "price")
    assert float(price.state) == pytest.approx(0.135)
    assert (price.attributes["company"], price.attributes["month_fee"]) == ("Uusi", 4.0)
    assert price.attributes["next_contract"] is None and "next_contract" not in entry.options
    (note,) = notes(hass).values()
    assert note["title"] == "Uusi sähkösopimus alkoi" and "Uusi, kiinteä 7,50 c/kWh, 4,00 €" in note["message"]
    freezer.move_to("2027-01-10 12:00+02:00")
    (change,) = receipt(entry, "2026-12-01", "2027-02-01")["changes"]
    assert change["at"] == begins and [part[0] for part in change["parts"]] == ["company", "price", "month"]


async def test_contract_that_began_while_home_assistant_was_off(hass, reader, entry, freezer):
    """The day on the receipt is that of the contract and not that of the start."""
    later = {"at": "2026-12-15 14:30:00", "options": {"price_source": "fixed", "price_seller": "Uusi", **PRICE}}
    await ready(hass, entry, next_contract=later)
    assert float(state(hass, "price").state) == pytest.approx(0.135) and "next_contract" not in entry.options
    assert receipt(entry, "2026-12-01", "2027-01-01")["changes"][0]["at"] == ms("2026-12-15")
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert len(entry.options["contract_history"]["elec"]) == 1 and len(notes(hass)) == 1


async def test_time_of_day(hass, reader, entry, freezer):
    await ready(hass, entry)
    r = await options(hass, entry, START[0], {**START[1], "at": "2026-12-20 14:30:00"}, PRICE)
    assert r["description_placeholders"]["ends"] == "2026-12-20 at 14:30"
    await hass.config_entries.options.async_configure(r["flow_id"], {})
    await hass.async_block_till_done()
    await go(hass, freezer, "2026-12-20 14:29:01.600+02:00")
    assert state(hass, "price").attributes["company"] == "Vanha"
    await go(hass, freezer, "2026-12-20 14:30:01.600+02:00")
    assert state(hass, "price").attributes["company"] == "Uusi"


async def test_from_spot_to_fixed_and_back(hass, reader, entry, freezer):
    """The known prices after the change are those of the new contract, or missing when nobody knows them."""
    await ready(hass, entry)
    later = {"at": "2026-12-21 00:00:00", "options": {"price_source": "spot", **SPOT}}
    hass.config_entries.async_update_entry(entry, options={**entry.options, "next_contract": later})
    await hass.async_block_till_done()
    price = state(hass, "price")
    assert price.attributes["next_price"] is None and price.attributes["next_contract"]["price"] is None
    assert price.attributes["next_contract"]["margin"] == 0.004

    prices = entry.runtime_data.prices
    prices.fixed, prices.source, prices.extra = None, "spot", 0.01
    at = prices.next.begins
    assert prices._slot(at - 900, 0.1) == pytest.approx(0.17) and prices._slot(at, 0.1) == pytest.approx(0.164)
    prices.source = "sensor"
    assert prices._slot(at, 0.1) is None


async def test_change_and_remove(hass, reader, entry):
    """A contract that waits is in the menu, and its answers are offered again."""
    await ready(hass, entry)
    r = await options(hass, entry)
    assert "coming" in r["menu_options"] and "coming_edit" not in r["menu_options"]
    hass.config_entries.options.async_abort(r["flow_id"])
    r = await options(hass, entry, {"next_step_id": "coming"})
    assert suggested(r)["at"] == AT and suggested(r)["price_seller"] == "Vanha" and suggested(r)["price_source"] == "fixed"
    hass.config_entries.options.async_abort(r["flow_id"])
    # The margin of the old company is not offered for the new one, and the old price never
    r = await options(hass, entry, *START)
    assert suggested(r) == {
        "price_month": "3",
        "price_fixed": None,
        "price_fixed_margin": "0",
        "price_fixed_other": "0",
        "contract_end": None,
        "contract_remind": 30,
    }
    r = await hass.config_entries.options.async_configure(r["flow_id"], {**PRICE, "price_fixed": "0"})
    assert r["errors"] == {"price_fixed": "no_price"}
    r = await hass.config_entries.options.async_configure(r["flow_id"], PRICE)
    await hass.config_entries.options.async_configure(r["flow_id"], {})
    await hass.async_block_till_done()

    r = await options(hass, entry, {"next_step_id": "coming_edit"})
    assert r["description_placeholders"]["coming"] == "Uusi, fixed 7.50 c/kWh, 2027-01-01 at 00:00"
    r = await hass.config_entries.options.async_configure(r["flow_id"], {"next_step_id": "coming"})
    assert suggested(r)["price_seller"] == "Uusi"
    r = await hass.config_entries.options.async_configure(r["flow_id"], START[1])
    assert suggested(r)["price_fixed"] == "7" and suggested(r)["price_fixed_margin"] == "0.5"
    hass.config_entries.options.async_abort(r["flow_id"])
    # Correcting the present contract leaves the coming one alone
    await options(
        hass, entry, {"next_step_id": "price"}, {"price_source": "fixed"}, {**PRICE, "price_month": "3", "price_fixed": "8"}
    )
    assert entry.options["next_contract"]["options"]["price_fixed"] == 7.0 and entry.options["price_fixed"] == 8

    await options(hass, entry, {"next_step_id": "coming_edit"}, {"next_step_id": "coming_remove"})
    assert "next_contract" not in entry.options and state(hass, "price").attributes["next_contract"] is None


async def test_same_company_keeps_the_margin_and_the_past_is_refused(hass, reader, entry):
    await ready(hass, entry)
    r = await options(hass, entry, START[0], {**START[1], "at": "2026-12-20 11:59:00"})
    assert r["errors"] == {"at": "past_moment"}
    r = await hass.config_entries.options.async_configure(r["flow_id"], {**START[1], "price_seller": "Vanha"})
    assert suggested(r)["price_fixed_margin"] == "0.9"


async def test_first_contract_and_spot_steps(hass, reader, entry):
    """A home without a price can give its first contract in advance. Spot asks where the price is fetched."""
    await setup(hass, entry)
    r = await options(hass, entry, START[0], {**START[1], "price_source": "spot"}, SPOT)
    assert r["step_id"] == "coming_check" and r["description_placeholders"]["price_new"] == "Spot price + 0.40 c/kWh"
    await hass.config_entries.options.async_configure(r["flow_id"], {})
    await hass.async_block_till_done()
    assert entry.options["next_contract"]["options"]["price_extra"] == 0.4


async def test_old_next_price_ends_when_the_new_contract_begins(hass, reader, entry, freezer):
    """A next price from older settings still works, and it stays on the receipt."""
    later = {"at": AT, "options": {"price_source": "fixed", "price_fixed_next": None, "price_fixed_from": None, **PRICE}}
    await ready(hass, entry, price_fixed_next=10.0, price_fixed_from="2026-12-25", next_contract=later)
    assert state(hass, "price").attributes["next_price"]["from"] == ms("2026-12-25")
    await go(hass, freezer, "2027-01-01 00:00:01.600+02:00")
    freezer.move_to("2027-01-10 12:00+02:00")
    assert [c["at"] for c in receipt(entry, "2026-12-01", "2027-02-01")["changes"]] == [ms("2026-12-25"), ms("2027-01-01")]
