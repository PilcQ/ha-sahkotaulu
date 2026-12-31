"""Tests for the earlier contracts on the receipt."""

from datetime import date

import pytest
from homeassistant.util import dt as dt_util

from custom_components.sahkotaulu.contracts import compare, for_receipt, settle, tax_at, timeline

from .test_integration import options, setup, state

FIXED = {"price_source": "fixed", "price_fixed": 8.0, "price_fixed_margin": 0.9, "price_seller": "Vanha", "price_month": 3.0}
MOVE = {
    "transfer_type": "general",
    "transfer_company": "Verkko",
    "transfer_price": 4.0,
    "transfer_month": 20.0,
    "electricity_tax": 2.0,
    "main_fuse": 25,
}
PRICE = ({"next_step_id": "price"}, {"price_source": "fixed", "price_seller": "Uusi", "price_month": 4.0})
NEW = {"price_fixed": 7.0, "price_fixed_margin": 0.5, "price_fixed_other": 0}


@pytest.fixture(autouse=True)
async def _time(hass, freezer):
    await hass.config.async_set_time_zone("Europe/Helsinki")
    hass.config.country = "FI"
    freezer.move_to("2026-12-20 12:00:00+02:00")


def ms(day):
    return round(dt_util.start_of_local_day(date.fromisoformat(day)).timestamp() * 1000)


def receipt(entry, first, last):
    return for_receipt(entry.options, ms(first) / 1000, ms(last) / 1000)


async def ready(hass, entry, **more):
    hass.config_entries.async_update_entry(entry, options={**entry.options, **FIXED, **MOVE, **more})
    await setup(hass, entry)


async def test_a_change_stays_on_the_receipt(hass, reader, entry):
    """The settings ask the day, and the receipt tells the change and the contracts of both times."""
    await ready(hass, entry)
    r = await options(hass, entry, *PRICE, NEW, {"change": "changed", "day": "2026-12-21"})
    assert r["errors"] == {"day": "future_day"}
    r = await hass.config_entries.options.async_configure(r["flow_id"], {"change": "changed", "day": "2026-12-10"})
    await hass.async_block_till_done()
    assert r["type"] == "create_entry" and state(hass, "price").attributes["contract_changes"] == 1
    found = receipt(entry, "2026-12-01", "2027-01-01")
    assert found["changes"] == [
        {
            "at": ms("2026-12-10"),
            "side": "elec",
            "parts": [["company", "Vanha", "Uusi"], ["price", 0.089, 0.075], ["month", 3.0, 4.0]],
        }
    ]
    assert found["terms"]["elec"] == [
        {"from": None, "company": "Vanha", "month": 3.0},
        {"from": ms("2026-12-10"), "company": "Uusi", "month": 4.0},
    ]
    assert found["terms"]["move"] == [{"from": None, "company": "Verkko", "month": 20.0, "tax": 0.02}]
    # Before and after the change there is only one contract
    assert [t["company"] for t in receipt(entry, "2026-11-01", "2026-12-01")["terms"]["elec"]] == ["Vanha"]
    after = receipt(entry, "2026-12-11", "2026-12-12")
    assert [t["company"] for t in after["terms"]["elec"]] == ["Uusi"] and not after["changes"]
    # The day of the change itself
    assert len(receipt(entry, "2026-12-10", "2026-12-11")["changes"]) == 1

    r = await options(hass, entry, *PRICE, {**NEW, "price_fixed": 6.0}, {"change": "changed", "day": "2026-12-10"})
    assert r["errors"] == {"day": "early_day"}


async def test_a_correction_and_a_first_contract_leave_no_mark(hass, reader, entry):
    """Only a new contract is a change."""
    await setup(hass, entry)
    r = await options(hass, entry, *PRICE, NEW)
    assert r["type"] == "create_entry" and "contract_history" not in entry.options
    r = await options(hass, entry, *PRICE, {**NEW, "price_fixed": 7.1}, {"change": "corrected", "day": "2026-12-20"})
    assert r["type"] == "create_entry" and entry.options["price_fixed"] == 7.1
    assert not receipt(entry, "2026-01-01", "2027-01-01")["changes"]
    # The same answers again ask nothing
    r = await options(hass, entry, *PRICE, {**NEW, "price_fixed": 7.1})
    assert r["type"] == "create_entry"


async def test_transfer_contract_and_fuse(hass, reader, entry):
    """A new product and a new fuse are changes of the transfer."""
    await ready(hass, entry)
    night = {"transfer_price": 4.0, "transfer_price_low": 2.0, "transfer_month": 25.0, "electricity_tax": 2.5}
    choice = {"transfer_type": "night", "transfer_company": "Verkko", "main_fuse": 25}
    day = {"change": "changed", "day": "2026-09-01"}
    await options(hass, entry, {"next_step_id": "transfer"}, choice, night, day)
    fuse = {"main_fuse": 35, "hour_limit": 8}
    await options(hass, entry, {"next_step_id": "limits"}, fuse, {**day, "day": "2026-10-01"})
    first, second = receipt(entry, "2026-01-01", "2027-01-01")["changes"]
    assert [part[0] for part in first["parts"]] == ["contract", "tax", "month"] and first["side"] == "move"
    assert first["parts"][0] == ["contract", ["general", None], ["night", None]]
    assert second["parts"] == [["fuse", 25, 35]]
    assert tax_at(entry.options) == [(0.0, 0.02), (ms("2026-09-01") / 1000, 0.025), (ms("2026-10-01") / 1000, 0.025)]


async def test_old_changes_by_hand(hass, reader, entry):
    """An older change can be added between others, and a wrong one removed."""
    await ready(hass, entry)
    menu = {"next_step_id": "contracts"}
    r = await options(hass, entry, menu)
    assert r["menu_options"] == ["past_price", "past_transfer"]
    hass.config_entries.options.async_abort(r["flow_id"])
    spot = {"day": "2026-06-01", "price_seller": "Vanha", "price_source": "spot", "price_month": 5}
    await options(hass, entry, menu, {"next_step_id": "past_price"}, spot)
    first = {**spot, "day": "2026-03-15", "price_seller": "Ensimmäinen"}
    r = await options(hass, entry, menu, {"next_step_id": "past_price"}, {**first, "day": "2026-06-01"})
    assert r["errors"] == {"day": "same_day"}
    hass.config_entries.options.async_abort(r["flow_id"])
    await options(hass, entry, menu, {"next_step_id": "past_price"}, first)
    past = {"day": "2026-09-01", "transfer_company": "Verkko", "transfer_type": "season", "main_fuse": 25}
    await options(hass, entry, menu, {"next_step_id": "past_transfer"}, {**past, "transfer_month": 9, "electricity_tax": 2})
    changes = receipt(entry, "2026-01-01", "2027-01-01")["changes"]
    assert [(c["at"], c["side"], c["parts"][0][0]) for c in changes] == [
        (ms("2026-03-15"), "elec", "company"),
        (ms("2026-06-01"), "elec", "contract"),
        (ms("2026-09-01"), "move", "contract"),
    ]
    assert changes[1]["parts"][0][1:] == [["spot", None], ["fixed", 0.089]]
    r = await options(hass, entry, menu, {"next_step_id": "forget_change"}, {"changes": ["elec 2026-06-01"]})
    assert r["type"] == "create_entry"
    assert len(receipt(entry, "2026-01-01", "2027-01-01")["changes"]) == 2


def test_a_price_that_began_by_itself():
    """The next fixed price is a change on its day, also after the settings have made it the present one."""
    old = {**FIXED, "price_fixed_next": 10.0, "price_fixed_from": "2026-12-01"}
    span = ms("2026-11-01") / 1000, ms("2027-01-01") / 1000
    parts = [["price", 0.089, 0.109]]
    assert [c["parts"] for c in for_receipt(old, *span)["changes"]] == [parts]
    new = {**FIXED, "price_fixed": 10.0, "price_seller": "Vanha"}
    new["contract_history"] = {"elec": settle(old, new, date(2026, 12, 20))}
    assert [(c["at"], c["parts"]) for c in for_receipt(new, *span)["changes"]] == [(ms("2026-12-01"), parts)]
    # One that has not begun is not told yet
    assert not for_receipt({**old, "price_fixed_from": "2026-12-28"}, *span)["changes"]


def test_price_list_of_the_company(monkeypatch):
    """A listed price changes by itself, but only after the contract began."""
    listed = {"transfer_type": "general", "transfer_company": "Alva Sähköverkko Oy", "transfer_listed": True}
    assert [p.start for p in timeline(listed, "move")] == [None, date(2027, 1, 1)]
    before = {"company": "Muu", "contract": "general", "fuse": 25.0, "month": 1.0, "tax": 2.0, "until": "2027-02-01"}
    later = timeline({**listed, "contract_history": {"move": [before]}}, "move")
    assert [(p.start, p.term["month"]) for p in later] == [(None, 1.0), (date(2027, 2, 1), 12.95)]


def test_a_name_that_was_missing_is_not_a_change():
    """Filling in the company tells more, but nothing has changed."""
    term = {"company": "", "contract": "spot", "month": 1.0, "margin": 0.4}
    assert compare(term, {**term, "company": "Oma"}) == [] and compare(None, term) == []
    assert compare(term, {**term, "margin": 0.5}) == [["margin", 0.4, 0.5]]


async def test_diagnostics_leave_out_earlier_companies(hass, reader, entry):
    """They could tell where the home is."""
    from custom_components.sahkotaulu.diagnostics import async_get_config_entry_diagnostics

    await ready(hass, entry)
    await options(hass, entry, *PRICE, NEW, {"change": "changed", "day": "2026-12-10"})
    assert "Vanha" not in str(await async_get_config_entry_diagnostics(hass, entry))
