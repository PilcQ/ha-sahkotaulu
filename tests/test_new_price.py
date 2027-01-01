"""The notice about a changed price of a company, when the user has typed the price."""

import json
from datetime import date

import pytest
from homeassistant.components.repairs import DOMAIN as REPAIRS
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import issue_registry as ir
from homeassistant.setup import async_setup_component

from custom_components.sahkotaulu import transfer_tariffs as tariffs
from custom_components.sahkotaulu.contracts import TRANSFER, in_force, timeline

from .test_price_list import VANTAA, answer, asked, changed, meter, next_day, settle, transfer  # noqa: F401

OWN = {
    "transfer_listed": False,
    "transfer_price": 3.3,
    "transfer_price_low": 0,
    "transfer_month": 4,
    "electricity_tax": 2.92,
}


def notices(hass):
    return [issue for (domain, _), issue in ir.async_get(hass).issues.items() if domain == "sahkotaulu" and issue.active]


async def ask(hass):
    """Open the only notice."""
    assert await async_setup_component(hass, REPAIRS, {})
    (issue,) = notices(hass)
    manager = hass.data[REPAIRS]["flow_manager"]
    return manager, await manager.async_init("sahkotaulu", context={"issue_id": issue.issue_id})


@pytest.fixture
async def told(hass, reader, meter):  # noqa: F811
    """A meter with typed prices, after the company has changed its price."""
    answer(reader, text=json.dumps(changed()))
    await meter(**OWN)
    assert len(asked(reader)) == 1


async def test_notice_tells_the_change(hass, told):
    _, step = await ask(hass)
    assert step["type"] is FlowResultType.MENU and step["menu_options"] == ["take", "keep", "later"]
    shown = step["description_placeholders"]
    before = tariffs.BUNDLED.companies[VANTAA].products["general"][0]
    assert f"| Transfer, c/kWh | 3.30 | {before.high:.2f} | **3.50** |" in shown["rows"]
    assert "**6.50**" in shown["rows"] and shown["rows"].count("\n") == 1  # the tax did not change
    assert shown["start"] == "2027-01-02" and shown["company"] == VANTAA


async def test_notice_in_finnish(hass, told):
    hass.config.language = "fi"
    _, step = await ask(hass)
    shown = step["description_placeholders"]
    assert "| Siirto, c/kWh | 3,30 | 3,30 | **3,50** |" in shown["rows"] and shown["start"] == "2.1.2027"


async def test_new_price_is_taken_from_its_day(hass, entry, told):
    manager, step = await ask(hass)
    done = await manager.async_configure(step["flow_id"], {"next_step_id": "take"})
    await settle(hass)
    assert done["type"] is FlowResultType.CREATE_ENTRY and not notices(hass)
    assert float(transfer(hass).state) == 0.035 and transfer(hass).attributes["month_fee"] == 6.5
    assert transfer(hass).attributes["price_checked"] == "2027-01-10"
    prices = [in_force(timeline(entry.options, TRANSFER), date(2027, 1, day))["price"] for day in (1, 2)]
    assert prices == [3.3, 3.5] and not entry.options["transfer_listed"]


async def test_own_price_is_kept_and_not_asked_again(hass, reader, entry, told, freezer):
    manager, step = await ask(hass)
    await manager.async_configure(step["flow_id"], {"next_step_id": "keep"})
    await settle(hass)
    assert not notices(hass) and entry.options["transfer_price"] == 3.3
    await next_day(hass, freezer)
    assert not notices(hass)
    answer(reader, text=json.dumps(changed(high=3.9, checked="2027-01-11")))
    await next_day(hass, freezer)
    assert len(notices(hass)) == 1


async def test_notice_stays_when_the_user_checks_first(hass, entry, told):
    manager, step = await ask(hass)
    done = await manager.async_configure(step["flow_id"], {"next_step_id": "later"})
    assert done["type"] is FlowResultType.ABORT and len(notices(hass)) == 1 and entry.options["transfer_price"] == 3.3
    # It goes away with the meter
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert not notices(hass)


async def test_only_changed_prices_are_taken(hass, reader, entry, meter):  # noqa: F811
    """A lower monthly fee of an apartment stays when only the price of energy changes."""
    fees = {str(size): fee for size, fee in tariffs.BUNDLED.companies[VANTAA].products["general"][0].fees.items()}
    answer(reader, text=json.dumps(changed(fees=fees)))
    await meter(**OWN)
    manager, step = await ask(hass)
    await manager.async_configure(step["flow_id"], {"next_step_id": "take"})
    await settle(hass)
    assert entry.options["transfer_price"] == 3.5 and entry.options["transfer_month"] == 4


@pytest.mark.parametrize(
    "options",
    [
        {"transfer_listed": True},
        {"transfer_updates": False},
        {"transfer_price": 3.5, "transfer_month": 6.5},  # the user knew it already
        {"transfer_company": "Oma Verkko Oy"},
        {"main_fuse": 100},
    ],
)
async def test_no_notice(hass, reader, meter, options):  # noqa: F811
    answer(reader, text=json.dumps(changed()))
    await meter(**OWN | options)
    assert not notices(hass)


async def test_difference_alone_is_not_told(hass, reader, entry, meter):  # noqa: F811
    await meter(**OWN | {"transfer_price": 9})
    assert not notices(hass) and entry.options["transfer_seen"]["prices"]["transfer_price"] != 9
    # Another main fuse has another fee, and it is not a change of the company
    hass.config_entries.async_update_entry(entry, options={**entry.options, "main_fuse": 35})
    await settle(hass)
    assert not notices(hass) and 35 in entry.options["transfer_seen"]["product"]


async def test_coming_price_is_told_on_its_day(hass, reader, meter, freezer):  # noqa: F811
    answer(reader, text=json.dumps(changed(start="2027-01-12")))
    await meter(**OWN)
    await next_day(hass, freezer)
    assert not notices(hass)
    await next_day(hass, freezer)
    assert len(notices(hass)) == 1
