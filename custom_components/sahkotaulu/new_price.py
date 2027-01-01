"""Tells when a company has changed the transfer price that the user has typed.

Typed prices are never changed without asking. They may differ from the price list on purpose, so only a change of the
list after the prices were saved is told. What the list said then is kept in the options.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir
from homeassistant.util import dt as dt_util

from .const import (
    CONF_COMPANY,
    CONF_FUSE,
    CONF_HISTORY,
    CONF_POWER_FEE,
    CONF_POWER_NIGHT,
    CONF_POWER_PRICE,
    CONF_POWER_RULE,
    CONF_POWER_THRESHOLD,
    CONF_TAX,
    CONF_TRANSFER,
    CONF_TRANSFER_CHECKED,
    CONF_TRANSFER_LISTED,
    CONF_TRANSFER_LOW,
    CONF_TRANSFER_MONTH,
    CONF_TRANSFER_PRICE,
    CONF_TRANSFER_SEEN,
    CONF_TRANSFER_UPDATES,
    DEFAULT_FUSE,
    DOMAIN,
    TRANSFERS,
)
from .contracts import SIDES, TRANSFER, UNTIL, close, history
from .transfer_tariffs import Tariff, find_tariffs

ISSUE = "new_transfer_price"


@dataclass(frozen=True, slots=True)
class NewPrice:
    """A change in the price list. The prices are by their option."""

    start: date
    before: dict[str, Any]
    now: dict[str, Any]  # everything that the list tells now
    changed: tuple[str, ...]


def as_options(tariff: Tariff, fuse: float) -> dict[str, Any]:
    """Return the prices of a tariff as options."""
    power = tariff.power
    return {
        **(
            {
                CONF_POWER_PRICE: power.price,
                CONF_POWER_THRESHOLD: power.threshold,
                CONF_POWER_RULE: str(power.rule),
                CONF_POWER_NIGHT: round(power.night_weight * 100),
            }
            if power
            else {}
        ),
        CONF_TRANSFER_PRICE: tariff.high,
        CONF_TRANSFER_LOW: tariff.low,
        CONF_TRANSFER_MONTH: tariff.month(fuse) or 0,
        CONF_TAX: tariff.tax,
    }


def _listed(options: Mapping[str, Any], today: date) -> tuple[date, dict[str, Any]] | None:
    """Return what the list tells of the product whose prices the user has typed, and since when."""
    company, kind = options.get(CONF_COMPANY), options.get(CONF_TRANSFER)
    if options.get(CONF_TRANSFER_LISTED) or not company or kind not in TRANSFERS:
        return None
    fuse = float(options.get(CONF_FUSE) or DEFAULT_FUSE)
    tariffs = find_tariffs(company, kind, fuse, today, bool(options.get(CONF_POWER_FEE)))
    return (tariffs[0].start, as_options(tariffs[0], fuse)) if tariffs else None


def _product(options: Mapping[str, Any]) -> list[Any]:
    return [options.get(key) or None for key in (CONF_COMPANY, CONF_TRANSFER, CONF_FUSE, CONF_POWER_FEE)]


def what_is_seen(options: Mapping[str, Any], today: date) -> dict[str, Any] | None:
    """Return what the list tells now and of which product, to be compared with later."""
    listed = _listed(options, today)
    return {"product": _product(options), "prices": listed[1]} if listed else None


def _seen(options: Mapping[str, Any]) -> dict[str, Any] | None:
    """Return the prices of the list that were kept, if they are of the same product and fuse as now."""
    seen = options.get(CONF_TRANSFER_SEEN)
    return seen["prices"] if seen and seen["product"] == _product(options) else None


def watches(entry: ConfigEntry) -> bool:
    """Tell whether the user has typed prices that can be compared with the list."""
    return _listed(entry.options, dt_util.now().date()) is not None


def find(options: Mapping[str, Any], today: date) -> NewPrice | None:
    """Return what has changed in the list since the user saved the prices, and is not what the user has."""
    seen, listed = _seen(options), _listed(options, today)
    if seen is None or listed is None:
        return None
    start, now = listed
    changed = tuple(key for key, value in now.items() if value not in (seen.get(key), options.get(key)))
    return NewPrice(start, seen, now, changed) if changed else None


@callback
def async_remember(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Begin from what the list tells now, when it was not kept with the prices or the main fuse has changed."""
    if _seen(entry.options) is None and (seen := what_is_seen(entry.options, dt_util.now().date())):
        hass.config_entries.async_update_entry(entry, options={**entry.options, CONF_TRANSFER_SEEN: seen})


@callback
def async_check(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Show a change in the repairs of Home Assistant, and take away one that is no longer true."""
    wanted = entry.options.get(CONF_TRANSFER_UPDATES, True)
    new = find(entry.options, dt_util.now().date()) if wanted else None
    # The day is in the name, so a change that the user has ignored does not hide the next one
    name = f"{ISSUE}_{entry.entry_id}_{new.start}" if new else None
    async_forget(hass, entry, name)
    if name:
        ir.async_create_issue(
            hass,
            DOMAIN,
            name,
            data={"entry_id": entry.entry_id},
            is_fixable=True,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE,
            translation_placeholders={"company": entry.options[CONF_COMPANY]},
        )


@callback
def async_forget(hass: HomeAssistant, entry: ConfigEntry, but: str | None = None) -> None:
    """Take away the notices of a meter."""
    mine = f"{ISSUE}_{entry.entry_id}_"
    for domain, name in list(ir.async_get(hass).issues):
        if domain == DOMAIN and name.startswith(mine) and name != but:
            ir.async_delete_issue(hass, domain, name)


@callback
def async_answer(hass: HomeAssistant, entry: ConfigEntry, new: NewPrice, take: bool) -> None:
    """Save the answer of the user. The prices that did not change in the list stay as the user typed them."""
    old = entry.options
    today = dt_util.now().date()
    options = {**old, CONF_TRANSFER_SEEN: what_is_seen(old, today), CONF_TRANSFER_CHECKED: today.isoformat()}
    if take:
        options |= {key: new.now[key] for key in new.changed}
        past = history(old, TRANSFER)
        # A contract that began after the change had the new price from its beginning
        if not past or past[-1][UNTIL] < new.start.isoformat():
            options[CONF_HISTORY] = {side: history(old, side) for side in SIDES} | {
                TRANSFER: close(old, TRANSFER, new.start)
            }
    hass.config_entries.async_update_entry(entry, options=options)
