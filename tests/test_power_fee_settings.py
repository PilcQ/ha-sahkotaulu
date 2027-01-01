"""Tests for the settings of the power fee."""

from datetime import date

import pytest
from homeassistant.data_entry_flow import FlowResultType

from custom_components.sahkotaulu.contracts import compare, comparison, for_receipt, power_fee_at, shadow_fee, timeline
from custom_components.sahkotaulu.diagnostics import async_get_config_entry_diagnostics
from custom_components.sahkotaulu.power_fee import PowerFee, Rule

from .test_integration import options, setup

DAY = date(2027, 1, 15)
HELEN = {"transfer_type": "night", "transfer_company": "Helen Sähköverkko Oy", "main_fuse": 25, "power_fee_enabled": True}
TRANSFER, LISTED, OWN = ({"next_step_id": step} for step in ("transfer", "transfer_listed", "transfer_own"))
PRICES = {"transfer_price": 3, "transfer_price_low": 1, "transfer_month": 10, "electricity_tax": 2.92}
FEE = {"power_fee_price": 2.5, "power_fee_rule": "top_1_monthly", "power_fee_night": 100}


@pytest.fixture(autouse=True)
async def _time(hass, freezer):
    await hass.config.async_set_time_zone("Europe/Helsinki")
    hass.config.country, hass.config.language = "FI", "fi"
    freezer.move_to("2027-01-15 12:00:00+02:00")


def suggested(result):
    return {str(key): (key.description or {}).get("suggested_value") for key in result["data_schema"].schema}


async def menu(hass, entry):
    r = await hass.config_entries.options.async_init(entry.entry_id)
    hass.config_entries.options.async_abort(r["flow_id"])
    return r["menu_options"]


async def test_old_settings_have_no_fee(hass, reader, entry):
    """Options of 1.3.1 load as they are, and the own prices stay in the form."""
    old = {"transfer_type": "night", "transfer_company": "Helen Sähköverkko Oy", "transfer_listed": False, **PRICES}
    hass.config_entries.async_update_entry(entry, options={**entry.options, "main_fuse": 25, **old})
    await setup(hass, entry)
    assert power_fee_at(entry.options, DAY) is None and shadow_fee(entry.options, DAY) is None
    r = await options(hass, entry, TRANSFER, {**HELEN, "power_fee_enabled": False})
    if r["type"] is FlowResultType.MENU:
        r = await hass.config_entries.options.async_configure(r["flow_id"], OWN)
    assert suggested(r)["transfer_price"] == 3 and "power_fee_price" not in suggested(r)
    hass.config_entries.options.async_abort(r["flow_id"])


async def test_fee_from_the_price_list(hass, reader, entry):
    await setup(hass, entry)
    r = await options(hass, entry, TRANSFER, HELEN)
    assert r["step_id"] == "transfer_found" and "1,97 €/kW" in r["description_placeholders"]["prices"]
    hass.config_entries.options.async_abort(r["flow_id"])
    await options(hass, entry, TRANSFER, HELEN, LISTED)
    assert power_fee_at(entry.options, DAY) == PowerFee(1.97, 0, Rule.TOP_3, 0.8)
    # Own prices start from the list
    r = await options(hass, entry, TRANSFER, HELEN, OWN)
    assert suggested(r)["power_fee_price"] == 1.97 and suggested(r)["power_fee_rule"] == "top_3_monthly"
    assert suggested(r)["power_fee_night"] == 80
    hass.config_entries.options.async_abort(r["flow_id"])
    r = await options(hass, entry, TRANSFER, HELEN | {"main_fuse": 100})
    assert r["step_id"] == "transfer_night"
    hass.config_entries.options.async_abort(r["flow_id"])
    assert "Helen" not in str(await async_get_config_entry_diagnostics(hass, entry))


async def test_own_terms(hass, reader, entry):
    """Typed terms win over the list, and an emptied threshold follows the national rule."""
    await setup(hass, entry)
    await options(hass, entry, TRANSFER, HELEN, OWN, PRICES | FEE | {"power_fee_threshold": 5})
    assert power_fee_at(entry.options, DAY) == PowerFee(2.5, 5, Rule.TOP_1)
    r = await options(hass, entry, TRANSFER, HELEN, OWN)
    assert suggested(r)["power_fee_price"] == 2.5 and suggested(r)["power_fee_threshold"] == 5
    hass.config_entries.options.async_abort(r["flow_id"])
    await options(hass, entry, TRANSFER, HELEN, OWN, PRICES | FEE)
    assert power_fee_at(entry.options, DAY).threshold == 8
    await options(hass, entry, TRANSFER, HELEN | {"main_fuse": 100}, PRICES | FEE)
    assert power_fee_at(entry.options, DAY).threshold == 0
    await options(hass, entry, TRANSFER, HELEN | {"main_fuse": 100}, PRICES | FEE | {"power_fee_threshold": 3})
    assert power_fee_at(entry.options, DAY).threshold == 3


async def test_removed_fee_stays_in_the_history(hass, reader, entry):
    await setup(hass, entry)
    await options(hass, entry, TRANSFER, HELEN, LISTED)
    answer = {"change": "changed", "day": "2027-01-10"}
    await options(hass, entry, TRANSFER, {**HELEN, "transfer_type": "general", "power_fee_enabled": False}, LISTED, answer)
    assert power_fee_at(entry.options, date(2027, 1, 9)).price == 1.97
    assert power_fee_at(entry.options, DAY) is None
    found = for_receipt(entry.options, 1798754400, 1801432800)
    assert ["power", 1.97, 0] in found["changes"][0]["parts"]


def test_changes_of_a_fee():
    term = {"company": "A", "contract": "night", "price": 3.0}
    fee = {"price": 2.0, "threshold": 8, "rule": "top_1_monthly", "night": 1.0}
    assert compare(term, term | {"power": fee}) == [["power", None, fee]]
    assert compare(term | {"power": fee}, term | {"power": dict(fee)}) == []
    by_hand = {"company": "A", "contract": "night", "month": 5}
    assert compare(by_hand, term | {"power": fee}) == []


async def test_simulation(hass, reader, entry):
    """It is for a contract without a fee."""
    await setup(hass, entry)
    assert "shadow" in await menu(hass, entry) and "comparison" not in await menu(hass, entry)
    await options(hass, entry, {"next_step_id": "shadow"}, {"shadow_calculation_enabled": True, "shadow_price": 2})
    assert shadow_fee(entry.options, DAY) == PowerFee(2, 8, Rule.TOP_1)
    assert shadow_fee({**entry.options, "main_fuse": 80}, DAY).threshold == 0
    await options(hass, entry, TRANSFER, HELEN, LISTED)
    assert shadow_fee(entry.options, DAY) is None and "shadow" not in await menu(hass, entry)
    hass.config.country = "SE"
    await options(hass, entry, TRANSFER, {"transfer_type": "none", "power_fee_enabled": False})
    assert "shadow" not in await menu(hass, entry)


async def test_comparison(hass, reader, entry):
    """Another product of the same company, from the list or typed."""
    await setup(hass, entry)
    await options(hass, entry, TRANSFER, HELEN, LISTED)
    step = {"next_step_id": "comparison"}
    r = await options(hass, entry, step)
    products = next(iter(r["data_schema"].schema.values())).config["options"]
    assert products[0] == "none" and products[-1] == "own" and "general" in products and "night_power" not in products
    hass.config_entries.options.async_abort(r["flow_id"])
    await options(hass, entry, step, {"product": "general"})
    other = comparison(entry.options, DAY)
    assert other["contract"] == "general" and other["price"] > 0 and "power" not in other
    general = {**entry.options, "transfer_type": "general", "power_fee_enabled": False}
    assert comparison(general, DAY) is None
    typed = {"transfer_type": "season", "transfer_price": 4, "transfer_price_low": 2, "transfer_month": 9, **FEE}
    await options(hass, entry, step, {"product": "own"}, typed)
    other = comparison(entry.options, DAY)
    assert (other["price"], other["tax"], other["power"]["price"], other["power"]["threshold"]) == (4, 2.92, 2.5, 8)
    r = await options(hass, entry, step, {"product": "own"})
    assert suggested(r)["transfer_price"] == 4
    hass.config_entries.options.async_abort(r["flow_id"])
    assert len(timeline(entry.options, "move")) >= 1
    await options(hass, entry, step, {"product": "none"})
    assert comparison(entry.options, DAY) is None
    await options(hass, entry, step, {"product": "general"})
    await options(hass, entry, TRANSFER, HELEN | {"transfer_company": "Oma Verkko Oy"}, PRICES | FEE)
    assert entry.options["comparison"] is None
