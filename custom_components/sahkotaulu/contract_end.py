"""Reminds the user in the repairs of Home Assistant when the electricity contract is about to end."""

from __future__ import annotations

from datetime import date, datetime

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_track_time_change
from homeassistant.util import dt as dt_util

from .const import CONF_CONTRACT_END, CONF_CONTRACT_REMIND, CONF_NEXT, CONF_SELLER, DOMAIN

ISSUE = "contract_ending"
ENDED = "contract_ended"
REMIND = 30  # days before the end, if the user has not chosen


def end_day(options: dict) -> date | None:
    """Return the last day of the contract, or None when it was not given."""
    try:
        return date.fromisoformat(str(options.get(CONF_CONTRACT_END) or ""))
    except ValueError:
        return None


def days_left(options: dict, today: date) -> int | None:
    """Return the days to the last day of the contract. It is negative when the contract has ended."""
    end = end_day(options)
    return None if end is None else (end - today).days


def remind_days(options: dict) -> int:
    """Return how many days before the end the reminder comes."""
    try:
        return max(1, int(options.get(CONF_CONTRACT_REMIND) or REMIND))
    except TypeError, ValueError:
        return REMIND


def _name(entry: ConfigEntry) -> str:
    return f"{ISSUE}_{entry.entry_id}"


@callback
def async_forget(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Take away the reminder of a meter."""
    ir.async_delete_issue(hass, DOMAIN, _name(entry))


@callback
def async_check(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Show the reminder when the end is near or has passed, and take it away when it is no longer true."""
    left = days_left(entry.options, dt_util.now().date())
    # A contract that is coming has already been given, so there is nothing to remind
    if left is None or left > remind_days(entry.options) or CONF_NEXT in entry.options:
        async_forget(hass, entry)
        return
    end = end_day(entry.options)
    assert end
    finnish = hass.config.language == "fi"
    ir.async_create_issue(
        hass,
        DOMAIN,
        _name(entry),
        is_fixable=False,
        severity=ir.IssueSeverity.WARNING,
        translation_key=ENDED if left < 0 else ISSUE,
        translation_placeholders={
            "company": entry.options.get(CONF_SELLER) or ("Sähkösopimus" if finnish else "Electricity contract"),
            "date": f"{end.day}.{end.month}.{end.year}" if finnish else end.isoformat(),
            "days": str(max(left, 0)),
        },
    )


@callback
def async_start(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Look at the contract now and every morning."""
    async_check(hass, entry)

    @callback
    def morning(_now: datetime) -> None:
        async_check(hass, entry)

    entry.async_on_unload(async_track_time_change(hass, morning, hour=7, minute=5, second=0))
