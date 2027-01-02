"""A contract of electricity that the user has given before it begins. It takes the place of the present one by itself."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date, datetime, timedelta
from typing import Any

from homeassistant.components import persistent_notification
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_track_utc_time_change
from homeassistant.util import dt as dt_util

from .const import (
    CONF_HISTORY,
    CONF_NEXT,
    CONF_PRICE_ENTITY,
    CONF_PRICE_EXTRA,
    CONF_PRICE_SOURCE,
    CONF_SELLER,
    CONF_SELLER_MONTH,
    DOMAIN,
    PRICE_FIXED,
    PRICE_NONE,
    PRICE_READER,
    PRICE_SENSOR,
    PRICE_SPOT,
)
from .contracts import ELECTRICITY, SIDES, close, compare, history, in_force, present, settle
from .coordinator import SahkotauluConfigEntry
from .price import FixedPrice, NextContract

NAMES = {
    PRICE_FIXED: ("Kiinteä", "Fixed"),
    PRICE_SPOT: ("Pörssihinta", "Spot price"),
    PRICE_READER: ("Cozify HANin hinta", "Price of Cozify HAN"),
}


def _clock(when: datetime, finnish: bool) -> str:
    return f"klo {when.hour}.{when.minute:02}" if finnish else f"at {when:%H:%M}"


def _day(day: date, finnish: bool) -> str:
    return f"{day.day}.{day.month}.{day.year}" if finnish else day.isoformat()


def describe(hass: HomeAssistant, options: Mapping[str, Any], reader: bool = False) -> dict[str, str]:
    """Tell a contract in words: the company, the price and the monthly fee."""
    finnish = hass.config.language == "fi"

    def number(value: float, digits: int = 3) -> str:
        text = f"{value:.{digits}f}"
        text = text.removesuffix("0") if digits == 3 else text
        return text.replace(".", ",") if finnish else text

    source = options.get(CONF_PRICE_SOURCE)
    if not source:  # from before the choice
        source = PRICE_SENSOR if options.get(CONF_PRICE_ENTITY) else PRICE_READER if reader else PRICE_NONE
    if source == PRICE_NONE:
        return {"company": options.get(CONF_SELLER) or "-", "price": "-", "month": "-"}
    if source == PRICE_SENSOR:
        entity_id = str(options.get(CONF_PRICE_ENTITY))
        price = state.name if (state := hass.states.get(entity_id)) else entity_id
    else:
        price = NAMES[source][0 if finnish else 1]
    if source == PRICE_FIXED:
        fixed = FixedPrice.from_options(options)
        price += f" {number(fixed.at(dt_util.utcnow().timestamp()) * 100)} c/kWh"
    elif extra := float(options.get(CONF_PRICE_EXTRA) or 0):
        price += f" + {number(extra)} c/kWh"
    currency = "€" if hass.config.currency == "EUR" else hass.config.currency
    return {
        "company": options.get(CONF_SELLER) or "-",
        "price": price,
        "month": f"{number(float(options.get(CONF_SELLER_MONTH) or 0), 2)} {currency}",
    }


def moments(hass: HomeAssistant, contract: NextContract) -> dict[str, str]:
    """Tell when the contract begins and the one before it ends. A day that is whole ends at 24."""
    finnish, begins = hass.config.language == "fi", contract.at
    if (begins.hour, begins.minute) == (0, 0):
        ends = f"{_day(begins.date() - timedelta(days=1), finnish)} {'klo 24' if finnish else 'at 24:00'}"
    else:
        ends = f"{_day(begins.date(), finnish)} {_clock(begins, finnish)}"
    return {"begins": f"{_day(begins.date(), finnish)} {_clock(begins, finnish)}", "ends": ends}


def _who(told: Mapping[str, str]) -> str:
    """Tell the company and the price. The price begins with a small letter after the company, unless it is a name."""
    company, price = told["company"], told["price"]
    if company == "-":
        return price
    if price.startswith((*NAMES[PRICE_FIXED], *NAMES[PRICE_SPOT])):
        price = price[0].lower() + price[1:]
    return f"{company}, {price}"


def one_line(hass: HomeAssistant, contract: NextContract) -> str:
    """Tell the contract in one line for the menu of the settings."""
    return f"{_who(describe(hass, contract.options))}, {moments(hass, contract)['begins']}"


@callback
def async_switch(hass: HomeAssistant, entry: SahkotauluConfigEntry) -> bool:
    """Take the coming contract into use if its time has come. Home Assistant may have been off at that moment."""
    old = entry.options
    contract = NextContract.from_options(old)
    if contract is None or dt_util.utcnow().timestamp() < contract.begins:
        return False
    options = {**old, **contract.options}
    del options[CONF_NEXT]
    day = contract.at.date()
    if compare(in_force(present(old, ELECTRICITY), day), in_force(present(options, ELECTRICITY), day)):
        past = close(old, ELECTRICITY, day)
    else:
        past = settle(old, options, day)
    if past or CONF_HISTORY in old:
        options[CONF_HISTORY] = {**{side: history(old, side) for side in SIDES}, ELECTRICITY: past}
    hass.config_entries.async_update_entry(entry, options=options)
    _tell(hass, entry, contract)
    return True


@callback
def _tell(hass: HomeAssistant, entry: SahkotauluConfigEntry, contract: NextContract) -> None:
    told, begins = describe(hass, contract.options), moments(hass, contract)["begins"]
    what = _who(told)
    link = f"/config/integrations/integration/{DOMAIN}"
    if hass.config.language == "fi":
        title = "Uusi sähkösopimus alkoi"
        text = (
            f"{what}, {told['month']} kuukaudessa. Sopimus alkoi {begins}.\n\n"
            f"Vertaa lukuja sopimukseesi. Jos ne eivät täsmää, korjaa ne [Sähkötaulun asetuksissa]({link})."
        )
    else:
        title = "The new electricity contract has begun"
        text = (
            f"{what}, {told['month']} a month. The contract began {begins}.\n\n"
            f"Compare the numbers with your contract. If they differ, correct them in the [settings of Sähkötaulu]({link})."
        )
    persistent_notification.async_create(hass, text, title, f"{DOMAIN}_contract_{entry.entry_id}")


@callback
def async_start(hass: HomeAssistant, entry: SahkotauluConfigEntry) -> None:
    """Wait for the coming contract. The clock is looked at every minute, because a timer of months would drift."""
    if CONF_NEXT not in entry.options:
        return

    @callback
    def look(now: datetime) -> None:
        contract = NextContract.from_options(entry.options)
        if contract and now.timestamp() >= contract.begins:
            # Saving the options loads the meter again, so the hour that has just ended is stored first
            entry.runtime_data.async_recount()
            async_switch(hass, entry)

    entry.async_on_unload(async_track_utc_time_change(hass, look, second=1))
