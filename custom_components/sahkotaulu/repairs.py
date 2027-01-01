"""Asks what to do when a company has changed the transfer price that the user has typed."""

from __future__ import annotations

from datetime import date
from typing import Any

from homeassistant.components.repairs import RepairsFlow
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.translation import async_get_translations
from homeassistant.util import dt as dt_util

from . import new_price
from .const import CONF_COMPANY, CONF_POWER_RULE, DOMAIN
from .transfer_tariffs import price_list


class NewPriceFlow(RepairsFlow):
    """Shows the change and lets the user choose."""

    def __init__(self, entry: ConfigEntry | None) -> None:
        """Remember the meter."""
        self._entry = entry

    def _new(self) -> new_price.NewPrice | None:
        return new_price.find(self._entry.options, dt_util.now().date()) if self._entry else None

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> Any:
        """Show what changed."""
        if (new := self._new()) is None or self._entry is None:
            return self.async_create_entry(data={})  # already settled in the settings
        options, language = self._entry.options, self.hass.config.language
        finnish = language == "fi"
        words = await async_get_translations(self.hass, language, "selector", {DOMAIN})

        def word(group: str, key: str) -> str:
            return words.get(f"component.{DOMAIN}.selector.{group}.options.{key}", key)

        def day(when: date) -> str:
            return f"{when.day}.{when.month}.{when.year}" if finnish else str(when)

        def shown(key: str, value: Any) -> str:
            if value is None:
                return "-"
            if key == CONF_POWER_RULE:
                return word("power_fee_rule", value)
            text = f"{float(value):.3f}".removesuffix("0")
            return text.replace(".", ",") if finnish else text

        rows = [
            f"| {word('transfer_price_row', key)} | {shown(key, options.get(key))} | {shown(key, new.before.get(key))} "
            f"| **{shown(key, new.now[key])}** |"
            for key in new.changed
        ]
        found = price_list(options[CONF_COMPANY])
        assert found
        return self.async_show_menu(
            step_id="init",
            menu_options=["take", "keep", "later"],
            description_placeholders={
                "company": options[CONF_COMPANY],
                "start": day(new.start),
                "rows": "\n".join(rows),
                "source": found.source,
                "checked": day(found.checked),
            },
        )

    def _answer(self, take: bool) -> Any:
        if self._entry and (new := self._new()):
            new_price.async_answer(self.hass, self._entry, new, take)
        return self.async_create_entry(data={})

    async def async_step_take(self, user_input: dict[str, Any] | None = None) -> Any:
        """Use the new prices from their first day."""
        return self._answer(True)

    async def async_step_keep(self, user_input: dict[str, Any] | None = None) -> Any:
        """Keep the typed prices, and do not ask about this change again."""
        return self._answer(False)

    async def async_step_later(self, user_input: dict[str, Any] | None = None) -> Any:
        """Change nothing. The notice stays."""
        return self.async_abort(reason="later")


async def async_create_fix_flow(hass: HomeAssistant, issue_id: str, data: dict[str, Any] | None) -> RepairsFlow:
    """Start the questions of a notice."""
    return NewPriceFlow(hass.config_entries.async_get_entry(str((data or {}).get("entry_id"))))
