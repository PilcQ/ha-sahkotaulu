"""Adding a meter in the user interface."""

from __future__ import annotations

import math
from collections.abc import Mapping
from datetime import date, datetime, time, timedelta
from typing import Any

import probatio
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, FlowType, OptionsFlow
from homeassistant.const import CONF_HOST, CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    BooleanSelector,
    DateSelector,
    DateTimeSelector,
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)
from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo
from homeassistant.util import dt as dt_util

from .appliances import can_learn
from .coming import describe, moments, one_line
from .const import (
    CLIMATE_ZONES,
    CONF_COMPANY,
    CONF_COMPARISON,
    CONF_CONTRACT_END,
    CONF_CONTRACT_REMIND,
    CONF_CURRENT_PHASES,
    CONF_ENERGY_EXPORT,
    CONF_ENERGY_IMPORT,
    CONF_EXTRA_HEAT,
    CONF_FAULT_PHONE,
    CONF_FIXED_FROM,
    CONF_FIXED_MARGIN,
    CONF_FIXED_NEXT,
    CONF_FIXED_OTHER,
    CONF_FLOOR_AREA,
    CONF_FUSE,
    CONF_HEATING,
    CONF_HISTORY,
    CONF_HOUR_LIMIT,
    CONF_NEXT,
    CONF_POWER,
    CONF_POWER_EXPORT,
    CONF_POWER_FEE,
    CONF_POWER_NIGHT,
    CONF_POWER_PHASES,
    CONF_POWER_PRICE,
    CONF_POWER_RULE,
    CONF_POWER_THRESHOLD,
    CONF_PRICE_ENTITY,
    CONF_PRICE_EXTRA,
    CONF_PRICE_FIXED,
    CONF_PRICE_SOURCE,
    CONF_RENOVATION,
    CONF_ROLE,
    CONF_SELLER,
    CONF_SELLER_MONTH,
    CONF_SHADOW,
    CONF_SHADOW_PRICE,
    CONF_SMALLEST_NEW,
    CONF_SOURCE,
    CONF_SPOT_BACKUP,
    CONF_SPOT_FIRST,
    CONF_TAX,
    CONF_TRANSFER,
    CONF_TRANSFER_CHECKED,
    CONF_TRANSFER_LISTED,
    CONF_TRANSFER_LOW,
    CONF_TRANSFER_MONTH,
    CONF_TRANSFER_PRICE,
    CONF_TRANSFER_SEEN,
    CONF_TRANSFER_UPDATES,
    CONF_VOLTAGE_PHASES,
    CONF_WATER,
    CONF_ZONE,
    DEFAULT_FUSE,
    DEFAULT_HOUR_LIMIT,
    DEFAULT_SHADOW_PRICE,
    DEFAULT_SMALLEST_NEW,
    DOMAIN,
    EXTRA_HEATS,
    FINNISH_COMPANIES,
    FINNISH_SELLERS,
    HEATINGS,
    PRICE_FIXED,
    PRICE_NONE,
    PRICE_READER,
    PRICE_SENSOR,
    PRICE_SPOT,
    ROLE_MAIN,
    ROLES,
    SOURCE_COZIFY,
    SOURCE_ENTITIES,
    TRANSFER_GENERAL,
    TRANSFER_NONE,
    TRANSFERS,
    WATERS,
)
from .contract_end import REMIND
from .contracts import ELECTRICITY, SIDES, TRANSFER, UNTIL, close, compare, history, in_force, present, settle
from .coordinator import SahkotauluConfigEntry
from .fault_services import FAULT_SERVICES, digits, fault_number, has_voltages
from .new_price import as_options, what_is_seen
from .power_fee import Rule
from .price import FixedPrice, NextContract, price_source
from .sources import SourceError
from .sources.cozify import CozifyHan
from .spot import chosen_sources, spot_sources
from .transfer_tariffs import Tariff, find_tariffs, price_list, tax_at

FIRST_TIME = {"first_time": True}  # the options open by themselves after a main meter was added
HOST_SCHEMA = probatio.Schema({probatio.Required(CONF_HOST): TextSelector()})


def _sensor(device_class: str) -> EntitySelector:
    return EntitySelector(EntitySelectorConfig(domain="sensor", device_class=device_class))


def _entities_schema(with_name: bool) -> probatio.Schema:
    fields: dict[Any, Any] = {probatio.Required(CONF_NAME): TextSelector()} if with_name else {}
    if with_name:
        fields[probatio.Required(CONF_ROLE, default=ROLE_MAIN)] = SelectSelector(
            SelectSelectorConfig(options=ROLES, translation_key=CONF_ROLE)
        )
    fields[probatio.Required(CONF_POWER)] = _sensor("power")
    fields[probatio.Optional(CONF_POWER_EXPORT)] = _sensor("power")
    for keys, device_class in (
        (CONF_POWER_PHASES, "power"),
        (CONF_CURRENT_PHASES, "current"),
        (CONF_VOLTAGE_PHASES, "voltage"),
        ((CONF_ENERGY_IMPORT, CONF_ENERGY_EXPORT), "energy"),
    ):
        for key in keys:
            fields[probatio.Optional(key)] = _sensor(device_class)
    return probatio.Schema(fields)


def _host(value: str) -> str:
    """Accept an address copied from the browser."""
    return value.strip().removeprefix("http://").removeprefix("https://").split("/")[0]


class SahkotauluConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add a Cozify HAN or any meter that Home Assistant already has."""

    VERSION = 1

    def __init__(self) -> None:
        """Start with nothing found."""
        self._host = ""
        self._title = ""
        self._data: dict[str, Any] = {}

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: SahkotauluConfigEntry) -> OptionsFlow:
        """Return the options."""
        return SahkotauluOptionsFlow()

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask what kind of meter it is."""
        return self.async_show_menu(step_id="user", menu_options=[SOURCE_COZIFY, SOURCE_ENTITIES])

    async def _identify(self, host: str) -> tuple[str, CozifyHan]:
        client = CozifyHan(async_get_clientsession(self.hass), host)
        return await client.async_identify(), client

    async def _create_cozify(self, host: str, client: CozifyHan) -> ConfigFlowResult:
        try:
            fuse = await client.async_main_fuse()
        except SourceError:
            fuse = None
        self._title = client.name
        self._data = {CONF_SOURCE: SOURCE_COZIFY, CONF_ROLE: ROLE_MAIN, CONF_HOST: host}
        return self._create(fuse) if fuse else await self.async_step_fuse()

    def _create(self, fuse: float) -> ConfigFlowResult:
        return self.async_create_entry(
            title=self._title, data=self._data, options={CONF_FUSE: fuse, CONF_HOUR_LIMIT: DEFAULT_HOUR_LIMIT}
        )

    async def async_step_fuse(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask the main fuse. There is no default, because a wrong one would promise room that is not there."""
        if user_input and CONF_FUSE in user_input:
            return self._create(user_input[CONF_FUSE])
        # Not required in the form, because Home Assistant fills a required number with its smallest value
        return self.async_show_form(
            step_id="fuse",
            data_schema=probatio.Schema({probatio.Optional(CONF_FUSE): _number("A", 250, 1, 6)}),
            errors={} if user_input is None else {CONF_FUSE: "no_fuse"},
        )

    async def async_on_create_entry(self, result: ConfigFlowResult) -> ConfigFlowResult:
        """Go on to the price and the transfer. Closing the window leaves the meter in use without them."""
        entry = result["result"]
        if entry.data[CONF_ROLE] == ROLE_MAIN:
            flow = await self.hass.config_entries.options.async_init(entry.entry_id, data=FIRST_TIME)
            result["next_flow"] = (FlowType.OPTIONS_FLOW, flow["flow_id"])
        return result

    async def async_step_cozify_han(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Add a Cozify HAN by its address."""
        errors: dict[str, str] = {}
        if user_input is not None:
            host = _host(user_input[CONF_HOST])
            try:
                uuid, client = await self._identify(host)
            except SourceError:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(uuid, raise_on_progress=False)
                self._abort_if_unique_id_configured(updates={CONF_HOST: host})
                return await self._create_cozify(host, client)
        return self.async_show_form(
            step_id=SOURCE_COZIFY,
            data_schema=self.add_suggested_values_to_schema(HOST_SCHEMA, user_input),
            errors=errors,
        )

    async def async_step_zeroconf(self, discovery_info: ZeroconfServiceInfo) -> ConfigFlowResult:
        """Handle a reader found on the network."""
        self._host = discovery_info.host
        try:
            uuid, client = await self._identify(self._host)
        except SourceError:
            return self.async_abort(reason="cannot_connect")
        await self.async_set_unique_id(uuid)
        self._abort_if_unique_id_configured(updates={CONF_HOST: self._host})
        self._title = client.name
        self.context["title_placeholders"] = {"name": client.name}
        return await self.async_step_discovery_confirm()

    async def async_step_discovery_confirm(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask before adding the reader that was found."""
        if user_input is not None:
            try:
                _, client = await self._identify(self._host)
            except SourceError:
                return self.async_abort(reason="cannot_connect")
            return await self._create_cozify(self._host, client)
        self._set_confirm_only()
        return self.async_show_form(step_id="discovery_confirm", description_placeholders={"name": self._title})

    async def async_step_entities(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Build a meter from sensors."""
        if user_input is not None:
            self._title = user_input.pop(CONF_NAME)
            self._data = {CONF_SOURCE: SOURCE_ENTITIES, **user_input}
            # Only the main meter is compared with the main fuse
            return await self.async_step_fuse() if user_input[CONF_ROLE] == ROLE_MAIN else self._create(DEFAULT_FUSE)
        return self.async_show_form(step_id=SOURCE_ENTITIES, data_schema=_entities_schema(True))

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Change the address or the sensors and keep the entities."""
        entry = self._get_reconfigure_entry()
        cozify = entry.data[CONF_SOURCE] == SOURCE_COZIFY
        errors: dict[str, str] = {}
        if user_input is not None:
            data: Mapping[str, Any] = {
                CONF_SOURCE: entry.data[CONF_SOURCE],
                CONF_ROLE: entry.data[CONF_ROLE],
                **user_input,
            }
            if cozify:
                host = _host(user_input[CONF_HOST])
                data = {**data, CONF_HOST: host}
                try:
                    uuid, _ = await self._identify(host)
                except SourceError:
                    errors["base"] = "cannot_connect"
                else:
                    await self.async_set_unique_id(uuid, raise_on_progress=False)
                    self._abort_if_unique_id_mismatch(reason="another_reader")
            if not errors:
                # The entry's update listener reloads it
                self.hass.config_entries.async_update_entry(entry, data=data)
                return self.async_abort(reason="reconfigure_successful")
        schema = HOST_SCHEMA if cozify else _entities_schema(False)
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(schema, user_input or entry.data),
            errors=errors,
        )


TYPED = (CONF_SELLER_MONTH, CONF_PRICE_FIXED, CONF_FIXED_MARGIN, CONF_FIXED_OTHER, CONF_FIXED_NEXT)


def _typed(unit: str) -> TextSelector:
    """Ask a decimal as text, since the number box of a phone does not always have the comma or the point."""
    return TextSelector(TextSelectorConfig(type=TextSelectorType.TEXT, suffix=unit))


def _number(unit: str, most: float, step: float, least: float = 0) -> NumberSelector:
    return NumberSelector(
        NumberSelectorConfig(min=least, max=most, step=step, unit_of_measurement=unit, mode=NumberSelectorMode.BOX)
    )


def _read(
    values: dict[str, Any], most: dict[str, float], optional: tuple[str, ...] = (), zero: tuple[str, ...] = ()
) -> tuple[dict[str, Any], dict[str, str]]:
    """Read typed decimals. Both the comma and the point work, as a phone cannot always type them in a number box."""
    read, errors = dict(values), {}
    for key, top in most.items():
        given = values.get(key)
        text = ("" if given is None else str(given)).strip().replace(" ", "").replace(",", ".")
        if not text and key in optional:
            read.pop(key, None)
            continue
        if not text and key in zero:
            read[key] = 0.0
            continue
        try:
            number = float(text)
        except ValueError:
            errors[key] = "not_a_number"
            continue
        if not math.isfinite(number) or not 0 <= number <= top:
            errors[key] = "out_of_range"
            continue
        read[key] = round(number, 6)
    read[CONF_CONTRACT_END] = values.get(CONF_CONTRACT_END) or None  # an emptied date is missing from the answer
    given = values.get(CONF_CONTRACT_REMIND)
    read[CONF_CONTRACT_REMIND] = int(given) if given else None  # empty is the usual time
    return read, errors


def _name(value: str | None) -> str:
    """Tidy a name that the user gave. An emptied field is missing from the answer."""
    return (value or "").strip()[:60]


class SahkotauluOptionsFlow(OptionsFlow):
    """Price of electricity, transfer, main fuse, hourly power limit and new appliances."""

    _choice: dict[str, Any]
    _new: dict[str, Any]  # options that wait for an answer about a change of the contract
    _coming = False  # the questions are about a contract that begins later
    _next: dict[str, Any]  # that contract, until the user has checked it
    _first = False  # the price and the transfer are asked one after the other, right after the meter was added

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask what to change. Only the main meter has a price."""
        if user_input == FIRST_TIME:
            return await self.async_step_first()
        # Home Assistant 2026.10 opens the options anew and leaves the flow that was made for it waiting
        manager = self.hass.config_entries.options
        for flow in manager.async_progress_by_handler(self.handler):
            if flow["step_id"] == "first" and flow["flow_id"] != self.flow_id:
                manager.async_abort(flow["flow_id"])
                return await self.async_step_first()
        if self.config_entry.data[CONF_ROLE] != ROLE_MAIN:
            return await self.async_step_limits()
        new = ["new_appliances"] if can_learn(self.config_entry) else []
        fault = ["fault_service"] if has_voltages(self.config_entry) else []
        later = NextContract.from_options(self.config_entry.options)
        return self.async_show_menu(
            step_id="init",
            menu_options=[
                "price",
                "coming_edit" if later else "coming",
                "transfer",
                *self._power_menu(),
                "contracts",
                "limits",
                "home",
                *fault,
                *new,
            ],
            description_placeholders={"coming": one_line(self.hass, later) if later else ""},
        )

    async def async_step_first(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Offer the price and the transfer right after the meter was added."""
        self._first = True
        return self.async_show_menu(step_id="first", menu_options=["price", "later"])

    async def async_step_later(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Leave the price for later."""
        return self.async_create_entry(data=dict(self.config_entry.options))

    def _power_menu(self) -> list[str]:
        """Return the pages about a power fee. The coming national fee is only for Finland."""
        options = self.config_entry.options
        known = options.get(CONF_TRANSFER) in TRANSFERS
        finnish = self.hass.config.country in (None, "FI")
        shadow = finnish and not (known and options.get(CONF_POWER_FEE))
        return [*(["comparison"] if known else []), *(["shadow"] if shadow else [])]

    async def _save(self, *changes: dict[str, Any]) -> ConfigFlowResult:
        if self._coming:
            self._next["options"] = {CONF_FIXED_NEXT: None, CONF_FIXED_FROM: None}
            for change in changes:
                self._next["options"] |= change
            return await self.async_step_coming_check()
        options = dict(self.config_entry.options)
        old = options.get(CONF_COMPANY) or ""
        for change in changes:
            options.update(change)
        company = options.get(CONF_COMPANY) or ""
        if company != old and (old or company in FAULT_SERVICES):
            # A typed number may be that of another company, and calling it would waste time in a real fault
            options[CONF_FAULT_PHONE] = None
        if company != old and CONF_COMPARISON in options:
            options[CONF_COMPARISON] = None  # it was a product of the other company
        if self._first:
            # Nothing was in use before, so there is no change of a contract to ask about
            if CONF_TRANSFER in options:
                return self.async_create_entry(data=options)
            self.hass.config_entries.async_update_entry(self.config_entry, options=options)
            return await self.async_step_transfer()
        self._new = options
        if self._changed():
            return self._ask_change()
        return self._keep()

    def _changed(self) -> list[str]:
        """Tell which contracts are not the same as before."""
        today, old = dt_util.now().date(), self.config_entry.options
        return [
            side for side in SIDES if compare(in_force(present(old, side), today), in_force(present(self._new, side), today))
        ]

    def _keep(self, histories: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Save, with the earlier contracts that the new options do not tell."""
        old = self.config_entry.options
        if histories is None:
            histories = {ELECTRICITY: settle(old, self._new, dt_util.now().date())}
        kept = {side: histories.get(side, history(old, side)) for side in SIDES}
        if any(kept.values()) or CONF_HISTORY in old:
            self._new[CONF_HISTORY] = kept
        return self.async_create_entry(data=self._new)

    def _ask_change(self, answer: dict[str, Any] | None = None, error: str | None = None) -> ConfigFlowResult:
        schema = probatio.Schema(
            {
                probatio.Required("change", default="changed"): SelectSelector(
                    SelectSelectorConfig(
                        options=["changed", "corrected"], translation_key="change", mode=SelectSelectorMode.LIST
                    )
                ),
                probatio.Required("day", default=dt_util.now().date().isoformat()): DateSelector(),
            }
        )
        return self.async_show_form(
            step_id="changed",
            data_schema=self.add_suggested_values_to_schema(schema, answer),
            errors={"day": error} if error else {},
        )

    async def async_step_changed(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask whether the contract changed, and when. The receipt shows a change but not a correction."""
        if user_input is None:
            return self._ask_change()
        if user_input["change"] == "corrected":
            return self._keep()
        old, day, sides = self.config_entry.options, date.fromisoformat(user_input["day"]), self._changed()
        if day > dt_util.now().date():
            return self._ask_change(user_input, "future_day")
        if any(past and past[-1][UNTIL] >= day.isoformat() for past in (history(old, side) for side in sides)):
            return self._ask_change(user_input, "early_day")
        return self._keep({side: close(old, side, day) for side in sides})

    @property
    def _shown(self) -> Mapping[str, Any]:
        """Return the options that the questions about the price begin from."""
        now = self.config_entry.options
        if not self._coming:
            return now
        later = NextContract.from_options(now)
        # The old price is not offered for the new contract, because it could be saved by mistake
        hidden = {CONF_PRICE_FIXED, CONF_FIXED_NEXT, CONF_FIXED_FROM}
        shown = {key: value for key, value in now.items() if key not in hidden} | dict(later.options if later else {})
        if "options" in self._next and (shown.get(CONF_SELLER) or "") != self._choice[CONF_SELLER]:
            for key in (CONF_PRICE_EXTRA, CONF_FIXED_MARGIN, CONF_FIXED_OTHER):
                shown.pop(key, None)  # those of another company
        return shown

    async def async_step_coming(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask when a new contract of electricity begins, with whom, and what kind of a price it has."""
        self._coming = True
        errors: dict[str, str] = {}
        reader = self.config_entry.data[CONF_SOURCE] == SOURCE_COZIFY
        if user_input is None:
            self._next = {}
        else:
            self._choice = {**user_input, CONF_SELLER: _name(user_input.get(CONF_SELLER))}
            self._next = {"at": self._choice.pop("at"), "options": {}}
            begins = NextContract.from_options({CONF_NEXT: self._next})
            if begins and begins.at > dt_util.now():
                return await getattr(self, f"async_step_price_{user_input[CONF_PRICE_SOURCE]}")()
            errors["at"] = "past_moment"
        shown = {**self._shown, **(user_input or {})}
        source = price_source(shown, reader)
        later = NextContract.from_options(self.config_entry.options)
        month = (dt_util.now().date().replace(day=1) + timedelta(days=32)).replace(day=1)
        at = later.at if later else datetime.combine(month, time())
        schema = probatio.Schema(
            {
                probatio.Required("at"): DateTimeSelector(),
                probatio.Optional(CONF_SELLER): self._names(FINNISH_SELLERS),
                probatio.Required(CONF_PRICE_SOURCE): self._sources(source, reader, none=False),
            }
        )
        values = {
            "at": f"{at:%Y-%m-%d %H:%M:%S}",
            **shown,
            CONF_PRICE_SOURCE: PRICE_FIXED if source == PRICE_NONE else source,
        }
        return self.async_show_form(
            step_id="coming", data_schema=self.add_suggested_values_to_schema(schema, values), errors=errors
        )

    async def async_step_coming_check(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Show the present and the new contract side by side before saving."""
        options = self.config_entry.options
        if user_input is not None:
            return self.async_create_entry(data={**options, CONF_NEXT: self._next})
        later = NextContract.from_options({CONF_NEXT: self._next})
        assert later
        now = describe(self.hass, options, self.config_entry.data[CONF_SOURCE] == SOURCE_COZIFY)
        new = describe(self.hass, later.options)
        return self.async_show_form(
            step_id="coming_check",
            data_schema=probatio.Schema({}),
            description_placeholders={
                **moments(self.hass, later),
                **{f"{key}_now": value for key, value in now.items()},
                **{f"{key}_new": value for key, value in new.items()},
            },
            last_step=True,
        )

    async def async_step_coming_edit(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Change or remove the contract that waits."""
        later = NextContract.from_options(self.config_entry.options)
        return self.async_show_menu(
            step_id="coming_edit",
            menu_options=["coming", "coming_remove"],
            description_placeholders={"coming": one_line(self.hass, later) if later else ""},
        )

    async def async_step_coming_remove(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Forget the contract that waits. The present one goes on."""
        return self.async_create_entry(
            data={key: value for key, value in self.config_entry.options.items() if key != CONF_NEXT}
        )

    async def async_step_contracts(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Add or remove earlier contracts."""
        forget = ["forget_change"] if any(history(self.config_entry.options, side) for side in SIDES) else []
        return self.async_show_menu(step_id="contracts", menu_options=["past_price", "past_transfer", *forget])

    def _past(
        self, side: str, step: str, fields: dict[Any, Any], user_input: dict[str, Any] | None, term: dict[str, Any]
    ) -> ConfigFlowResult:
        """Ask an earlier contract, and the day when the next one began."""
        errors: dict[str, str] = {}
        old = self.config_entry.options
        if user_input is not None:
            day = user_input["day"]
            if day > dt_util.now().date().isoformat():
                errors["day"] = "future_day"
            elif any(past[UNTIL] == day for past in history(old, side)):
                errors["day"] = "same_day"
            else:
                past = sorted([*history(old, side), {**term, UNTIL: day}], key=lambda one: one[UNTIL])
                self._new = dict(old)
                return self._keep({side: past})
        schema = probatio.Schema({probatio.Required("day"): DateSelector(), **fields})
        return self.async_show_form(
            step_id=step, data_schema=self.add_suggested_values_to_schema(schema, user_input), errors=errors
        )

    async def async_step_past_price(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask an earlier contract of electricity."""
        given = user_input or {}
        source = given.get(CONF_PRICE_SOURCE)
        term = {
            "company": _name(given.get(CONF_SELLER)),
            "contract": source,
            "month": given.get(CONF_SELLER_MONTH, 0),
            **({"price": given[CONF_PRICE_FIXED]} if source == PRICE_FIXED and CONF_PRICE_FIXED in given else {}),
        }
        select = SelectSelector(
            SelectSelectorConfig(
                options=[PRICE_SPOT, PRICE_FIXED], translation_key=CONF_PRICE_SOURCE, mode=SelectSelectorMode.LIST
            )
        )
        fields = {
            probatio.Optional(CONF_SELLER): self._names(FINNISH_SELLERS),
            probatio.Required(CONF_PRICE_SOURCE, default=PRICE_FIXED): select,
            probatio.Optional(CONF_PRICE_FIXED): _number("c/kWh", 1000, 0.001),
            probatio.Required(CONF_SELLER_MONTH, default=0): self._per_month(),
        }
        return self._past(ELECTRICITY, "past_price", fields, user_input, term)

    async def async_step_past_transfer(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask an earlier contract of transfer."""
        given = user_input or {}
        term = {
            "company": _name(given.get(CONF_COMPANY)),
            "contract": given.get(CONF_TRANSFER),
            "fuse": given.get(CONF_FUSE),
            "month": given.get(CONF_TRANSFER_MONTH, 0),
            "tax": given.get(CONF_TAX, 0),
        }
        select = SelectSelector(
            SelectSelectorConfig(options=TRANSFERS, translation_key=CONF_TRANSFER, mode=SelectSelectorMode.LIST)
        )
        options = self.config_entry.options
        tax = options.get(CONF_TAX, tax_at(dt_util.now().date()) if self.hass.config.country == "FI" else 0)
        fields = {
            probatio.Optional(CONF_COMPANY): self._names(FINNISH_COMPANIES),
            probatio.Required(CONF_TRANSFER, default=TRANSFER_GENERAL): select,
            probatio.Required(CONF_FUSE, default=options.get(CONF_FUSE, DEFAULT_FUSE)): _number("A", 250, 1, 6),
            probatio.Required(CONF_TRANSFER_MONTH, default=0): self._per_month(),
            probatio.Required(CONF_TAX, default=tax): _number("c/kWh", 100, 0.001),
        }
        return self._past(TRANSFER, "past_transfer", fields, user_input, term)

    async def async_step_forget_change(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Remove changes that were saved by mistake."""
        old, finnish = self.config_entry.options, self.hass.config.language == "fi"
        if user_input is not None:
            self._new = dict(old)
            gone = user_input["changes"]
            return self._keep(
                {side: [past for past in history(old, side) if f"{side} {past[UNTIL]}" not in gone] for side in SIDES}
            )
        names = {ELECTRICITY: "Sähkö" if finnish else "Electricity", TRANSFER: "Siirto" if finnish else "Transfer"}

        def label(side: str, past: dict[str, Any]) -> str:
            day = date.fromisoformat(past[UNTIL])
            text = f"{day.day}.{day.month}.{day.year}" if finnish else day.isoformat()
            return ", ".join(filter(None, (f"{text} {names[side]}", past.get("company"))))

        choices = [
            SelectOptionDict(value=f"{side} {past[UNTIL]}", label=label(side, past))
            for side in SIDES
            for past in history(old, side)
        ]
        select = SelectSelector(SelectSelectorConfig(options=choices, multiple=True, mode=SelectSelectorMode.LIST))
        return self.async_show_form(
            step_id="forget_change", data_schema=probatio.Schema({probatio.Required("changes", default=list): select})
        )

    def _form(self, step: str, fields: dict[Any, Any], suggested: dict[str, Any] | None = None) -> ConfigFlowResult:
        values = {**(suggested or {}), **self._shown}
        schema = self.add_suggested_values_to_schema(probatio.Schema(fields), values)
        return self.async_show_form(step_id=step, data_schema=schema)

    def _names(self, finnish: list[str]) -> SelectSelector | TextSelector:
        """Ask a company. In Finland there is a list, and any other name can be typed."""
        if self.hass.config.country != "FI":
            return TextSelector()
        return SelectSelector(SelectSelectorConfig(options=finnish, custom_value=True, mode=SelectSelectorMode.DROPDOWN))

    def _per_month(self, typed: bool = False) -> NumberSelector | TextSelector:
        """Ask a monthly fee. The fee of the present price is typed as text."""
        currency = self.hass.config.currency
        unit = "€" if currency == "EUR" else currency
        return _typed(unit) if typed else _number(unit, 10000, 0.01)

    def _texts(self, values: Mapping[str, Any], keys: tuple[str, ...]) -> dict[str, Any]:
        """Return the values with the numbers of the typed fields as text, with the comma in Finnish."""
        shown = dict(values)
        for key in keys:
            given = shown.get(key)
            if isinstance(given, (int, float)) and not isinstance(given, bool):
                text = f"{given:.6f}".rstrip("0").rstrip(".")
                shown[key] = text.replace(".", ",") if self.hass.config.language.startswith("fi") else text
            elif given is None:
                shown.pop(key, None)
        return shown

    def _month_field(self) -> dict[Any, Any]:
        """Ask the monthly fee with the price it belongs to, on the same page."""
        return {probatio.Optional(CONF_SELLER_MONTH): self._per_month(typed=True)}

    def _page(
        self, step: str, fields: dict[Any, Any], values: Mapping[str, Any], errors: dict[str, str] | None = None
    ) -> ConfigFlowResult:
        """Show the page of a price. The monthly fee is on it, so everything of the price is on one page."""
        shown = {CONF_SELLER_MONTH: 0, **self._shown, **values}
        if not shown.get(CONF_CONTRACT_END):
            shown.pop(CONF_CONTRACT_END, None)
        shown[CONF_CONTRACT_REMIND] = shown.get(CONF_CONTRACT_REMIND) or REMIND
        schema = self.add_suggested_values_to_schema(
            probatio.Schema(
                {
                    **self._month_field(),
                    **fields,
                    probatio.Optional(CONF_CONTRACT_END): DateSelector(),
                    probatio.Optional(CONF_CONTRACT_REMIND): _number("", 365, 1, 1),
                }
            ),
            self._texts(shown, TYPED),
        )
        return self.async_show_form(step_id=step, data_schema=schema, errors=errors or {})

    def _sources(self, source: str, reader: bool, none: bool) -> SelectSelector:
        """Ask where the price comes from."""
        # The web services give the price of Finland
        spot = self.hass.config.country in (None, "FI") or source == PRICE_SPOT
        sources = [
            *([PRICE_SPOT] if spot else []),
            *([PRICE_READER] if reader else []),
            PRICE_SENSOR,
            PRICE_FIXED,
            *([PRICE_NONE] if none else []),
        ]
        return SelectSelector(
            SelectSelectorConfig(options=sources, translation_key=CONF_PRICE_SOURCE, mode=SelectSelectorMode.LIST)
        )

    async def async_step_price(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask where the price comes from."""
        reader = self.config_entry.data[CONF_SOURCE] == SOURCE_COZIFY
        if user_input is not None:
            self._choice = {**user_input, CONF_SELLER: _name(user_input.get(CONF_SELLER))}
            source = user_input[CONF_PRICE_SOURCE]
            if source == PRICE_NONE:
                return await self._save(
                    self._choice, {CONF_SELLER_MONTH: 0, CONF_CONTRACT_END: None, CONF_CONTRACT_REMIND: None}
                )
            return await getattr(self, f"async_step_price_{source}")()
        source = price_source(self.config_entry.options, reader)
        fields = {
            probatio.Required(CONF_PRICE_SOURCE): self._sources(source, reader, none=not reader),
            probatio.Optional(CONF_SELLER): self._names(FINNISH_SELLERS),
        }
        # The first time nothing is chosen for the user, except the price of the reader
        return self._form("price", fields, {} if self._first and not reader else {CONF_PRICE_SOURCE: source})

    async def async_step_price_spot(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask where the spot price is fetched first, and where if that fails."""
        errors: dict[str, str] = {}
        if user_input is not None:
            read, errors = _read(user_input, {CONF_SELLER_MONTH: 10000}, zero=(CONF_SELLER_MONTH,))
            if errors:
                pass
            elif user_input[CONF_SPOT_FIRST] != user_input[CONF_SPOT_BACKUP]:
                return await self._save(self._choice, read)
            else:
                errors[CONF_SPOT_BACKUP] = "same_source"
        select = SelectSelector(
            SelectSelectorConfig(
                options=spot_sources(self.hass), translation_key="spot_source", mode=SelectSelectorMode.DROPDOWN
            )
        )
        first, backup = chosen_sources(self.hass, self._shown)
        fields = {
            probatio.Required(CONF_SPOT_FIRST): select,
            probatio.Required(CONF_SPOT_BACKUP): select,
            probatio.Required(CONF_PRICE_EXTRA, default=0): _number("c/kWh", 100, 0.001),
        }
        extra = self._shown.get(CONF_PRICE_EXTRA, 0)
        now = user_input or {CONF_SPOT_FIRST: first, CONF_SPOT_BACKUP: backup, CONF_PRICE_EXTRA: extra}
        return self._page("price_spot", fields, now, errors)

    async def async_step_price_cozify(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask the margin that the seller adds to the price of the reader."""
        errors: dict[str, str] = {}
        if user_input is not None:
            read, errors = _read(user_input, {CONF_SELLER_MONTH: 10000}, zero=(CONF_SELLER_MONTH,))
            if not errors:
                return await self._save(self._choice, read)
        fields = {probatio.Required(CONF_PRICE_EXTRA, default=0): _number("c/kWh", 100, 0.001)}
        return self._page("price_cozify", fields, user_input or {}, errors)

    async def async_step_price_fixed(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask a price that stays the same until the next one, in the parts of the bill, with the monthly fee."""
        errors: dict[str, str] = {}
        if user_input is not None:
            most = {CONF_SELLER_MONTH: 10000, CONF_PRICE_FIXED: 1000, CONF_FIXED_MARGIN: 1000, CONF_FIXED_OTHER: 1000}
            read, errors = _read(
                user_input,
                {**most, CONF_FIXED_NEXT: 1000},
                optional=(CONF_FIXED_NEXT,),
                zero=(CONF_SELLER_MONTH, CONF_FIXED_MARGIN, CONF_FIXED_OTHER),
            )
            coming = {key: read.get(key) for key in (CONF_FIXED_NEXT, CONF_FIXED_FROM)}
            if errors:
                pass
            elif self._coming and not read[CONF_PRICE_FIXED]:
                errors[CONF_PRICE_FIXED] = "no_price"
            elif (coming[CONF_FIXED_NEXT] is None) == (coming[CONF_FIXED_FROM] is None):
                # Emptied fields are missing from the answer
                return await self._save(self._choice, read, coming)
            else:
                errors["base"] = "next_price"
        now = FixedPrice.from_options(self._shown).form()
        # A next price from before coming.py can still be changed here
        waiting = {probatio.Optional(CONF_FIXED_NEXT): _typed("c/kWh"), probatio.Optional(CONF_FIXED_FROM): DateSelector()}
        fields = {
            probatio.Required(CONF_PRICE_FIXED): _typed("c/kWh"),
            probatio.Optional(CONF_FIXED_MARGIN): _typed("c/kWh"),
            probatio.Optional(CONF_FIXED_OTHER): _typed("c/kWh"),
            **(waiting if CONF_FIXED_NEXT in now else {}),
        }
        return self._page("price_fixed", fields, user_input or now, errors)

    async def async_step_price_sensor(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask the sensor that knows the price."""
        errors: dict[str, str] = {}
        if user_input is not None:
            read, errors = _read(user_input, {CONF_SELLER_MONTH: 10000}, zero=(CONF_SELLER_MONTH,))
            if not errors:
                return await self._save(self._choice, read)
        fields = {
            probatio.Required(CONF_PRICE_ENTITY): EntitySelector(EntitySelectorConfig(domain="sensor")),
            probatio.Required(CONF_PRICE_EXTRA, default=0): _number("c/kWh", 100, 0.001),
        }
        return self._page("price_sensor", fields, user_input or {}, errors)

    async def async_step_transfer(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask the kind of the transfer. In Finland also the company and the fuse, because its prices may be known."""
        finnish = self.hass.config.country == "FI"
        if user_input is not None:
            self._choice = {**user_input, CONF_TRANSFER_LISTED: False}
            if finnish:
                self._choice[CONF_COMPANY] = _name(user_input.get(CONF_COMPANY))
            if user_input[CONF_TRANSFER] == TRANSFER_NONE:
                self._choice[CONF_POWER_FEE] = False
                return await self._save(self._choice)
            if self._tariffs():
                return await self.async_step_transfer_found()
            return await self.async_step_transfer_own()
        select = SelectSelector(
            SelectSelectorConfig(
                options=[*TRANSFERS, TRANSFER_NONE], translation_key=CONF_TRANSFER, mode=SelectSelectorMode.LIST
            )
        )
        fields: dict[Any, Any] = {probatio.Required(CONF_TRANSFER, default=TRANSFER_GENERAL): select}
        if finnish:
            fields[probatio.Optional(CONF_COMPANY)] = self._names(FINNISH_COMPANIES)
            fields[probatio.Required(CONF_FUSE, default=DEFAULT_FUSE)] = _number("A", 250, 1, 6)
        fields[probatio.Required(CONF_POWER_FEE, default=False)] = BooleanSelector()
        if finnish:
            fields[probatio.Required(CONF_TRANSFER_UPDATES, default=True)] = BooleanSelector()
        return self._form("transfer", fields)

    def _tariffs(self) -> list[Tariff]:
        """Find the prices of the chosen company, if they are known."""
        if CONF_COMPANY not in self._choice:
            return []
        choice = self._choice
        return find_tariffs(
            choice[CONF_COMPANY], choice[CONF_TRANSFER], choice[CONF_FUSE], dt_util.now().date(), choice[CONF_POWER_FEE]
        )

    async def async_step_transfer_found(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Show the prices of the company, and let the user follow them or give other ones."""
        finnish = self.hass.config.language == "fi"

        def number(value: float) -> str:
            text = f"{value:.3f}".removesuffix("0")
            return text.replace(".", ",") if finnish else text

        def day(when: date) -> str:
            return f"{when.day}.{when.month}.{when.year}" if finnish else str(when)

        def row(tariff: Tariff) -> str:
            prices = number(tariff.high) + (f" / {number(tariff.low)}" if tariff.low else "")
            power = f", {number(tariff.power.price)} €/kW" if tariff.power else ""
            return f"- {day(tariff.start)}: {prices} c/kWh, {number(tariff.month(self._choice[CONF_FUSE]) or 0)} €{power}"

        company = self._choice[CONF_COMPANY]
        found = price_list(company)
        assert found
        return self.async_show_menu(
            step_id="transfer_found",
            menu_options=["transfer_listed", "transfer_own"],
            description_placeholders={
                "company": company,
                "fuse": f"{self._choice[CONF_FUSE]:g}",
                "prices": "\n".join(row(tariff) for tariff in self._tariffs()),
                "source": found.source,
                "checked": day(found.checked),
            },
        )

    async def async_step_transfer_listed(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Follow the price list. The prices of today are kept too, for the case that the list loses the company."""
        prices = as_options(self._tariffs()[0], self._choice[CONF_FUSE])
        return await self._save(self._choice, prices, {CONF_TRANSFER_LISTED: True})

    async def async_step_transfer_own(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Go to the prices of the chosen kind."""
        return await getattr(self, f"async_step_transfer_{self._choice[CONF_TRANSFER]}")()

    async def _transfer(self, step: str, user_input: dict[str, Any] | None, *prices: str) -> ConfigFlowResult:
        finnish = self.hass.config.country == "FI"
        if user_input is not None:
            named = {} if finnish else {CONF_COMPANY: _name(user_input.get(CONF_COMPANY))}
            # An emptied field is missing from the answer
            limit = {CONF_POWER_THRESHOLD: user_input.get(CONF_POWER_THRESHOLD)} if self._choice[CONF_POWER_FEE] else {}
            today = dt_util.now().date()
            seen = what_is_seen({**self.config_entry.options, **self._choice}, today)
            checked = {CONF_TRANSFER_CHECKED: today.isoformat(), CONF_TRANSFER_SEEN: seen}
            return await self._save(self._choice, user_input, named, limit, checked)
        options = self.config_entry.options
        fields: dict[Any, Any] = {} if finnish else {probatio.Optional(CONF_COMPANY): TextSelector()}
        fields |= {probatio.Required(key): _number("c/kWh", 1000, 0.001) for key in prices}
        fields[probatio.Required(CONF_TRANSFER_MONTH, default=0)] = self._per_month()
        fields[probatio.Required(CONF_TAX, default=0)] = _number("c/kWh", 100, 0.001)
        if self._choice[CONF_POWER_FEE]:
            fields |= self._power_fields()
        suggested: dict[str, Any] = {CONF_TAX: tax_at(dt_util.now().date()) if finnish else 0, **options}
        same = all(options.get(key) == self._choice.get(key) for key in (CONF_TRANSFER, CONF_COMPANY))
        same = same and bool(options.get(CONF_POWER_FEE)) == self._choice[CONF_POWER_FEE]
        if (tariffs := self._tariffs()) and (options.get(CONF_TRANSFER_LISTED) or not same):
            # The saved prices are those of another company or product, or of the day when the list was chosen
            suggested |= as_options(tariffs[0], self._choice[CONF_FUSE])
        schema = self.add_suggested_values_to_schema(probatio.Schema(fields), suggested)
        return self.async_show_form(step_id=step, data_schema=schema)

    def _per_kilowatt(self) -> NumberSelector:
        currency = self.hass.config.currency
        return _number(f"{'€' if currency == 'EUR' else currency}/kW", 10000, 0.01)

    def _power_fields(self, price: Any = None) -> dict[Any, Any]:
        """Ask the terms of a power fee."""
        rules = SelectSelector(
            SelectSelectorConfig(options=list(Rule), translation_key=CONF_POWER_RULE, mode=SelectSelectorMode.LIST)
        )
        return {
            price or probatio.Required(CONF_POWER_PRICE): self._per_kilowatt(),
            probatio.Optional(CONF_POWER_THRESHOLD): _number("kW", 250, 0.1),
            probatio.Required(CONF_POWER_RULE, default=str(Rule.TOP_1)): rules,
            probatio.Required(CONF_POWER_NIGHT, default=100): _number("%", 100, 1, 1),
        }

    async def async_step_shadow(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask whether to work out the coming national power fee."""
        if user_input is not None:
            return await self._save(user_input)
        fields = {
            probatio.Required(CONF_SHADOW, default=False): BooleanSelector(),
            probatio.Required(CONF_SHADOW_PRICE, default=DEFAULT_SHADOW_PRICE): self._per_kilowatt(),
        }
        return self._form("shadow", fields)

    async def async_step_comparison(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask the other product of the same company that the receipt compares with."""
        options, now = self.config_entry.options, self.config_entry.options.get(CONF_COMPARISON) or {}

        def name(product: Mapping[str, Any]) -> str:
            return f"{product[CONF_TRANSFER]}{'_power' if product.get(CONF_POWER_FEE) else ''}"

        products = [{CONF_TRANSFER: kind, CONF_POWER_FEE: power} for kind in TRANSFERS for power in (False, True)]
        today, company, fuse = dt_util.now().date(), options.get(CONF_COMPANY) or "", options.get(CONF_FUSE, DEFAULT_FUSE)
        listed = {
            name(product): product
            for product in products
            if name(product) != name(options)
            and find_tariffs(company, product[CONF_TRANSFER], fuse, today, product[CONF_POWER_FEE])
        }
        if user_input is not None:
            if (choice := user_input["product"]) == "own":
                return await self.async_step_comparison_own()
            return await self._save(
                {CONF_COMPARISON: {**listed[choice], CONF_TRANSFER_LISTED: True} if choice in listed else None}
            )
        present = "none" if not now else name(now) if now.get(CONF_TRANSFER_LISTED) else "own"
        select = SelectSelector(
            SelectSelectorConfig(
                options=["none", *listed, "own"], translation_key="comparison_product", mode=SelectSelectorMode.LIST
            )
        )
        default = present if present in ("none", "own", *listed) else "none"
        schema = probatio.Schema({probatio.Required("product", default=default): select})
        return self.async_show_form(step_id="comparison", data_schema=schema)

    async def async_step_comparison_own(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask the prices of the other product. Without a price for the power it has no power fee."""
        if user_input is not None:
            return await self._save({CONF_COMPARISON: {**user_input, CONF_POWER_FEE: user_input[CONF_POWER_PRICE] > 0}})
        kinds = SelectSelector(
            SelectSelectorConfig(options=TRANSFERS, translation_key=CONF_TRANSFER, mode=SelectSelectorMode.LIST)
        )
        fields: dict[Any, Any] = {
            probatio.Required(CONF_TRANSFER, default=TRANSFER_GENERAL): kinds,
            probatio.Required(CONF_TRANSFER_PRICE): _number("c/kWh", 1000, 0.001),
            probatio.Required(CONF_TRANSFER_LOW, default=0): _number("c/kWh", 1000, 0.001),
            probatio.Required(CONF_TRANSFER_MONTH, default=0): self._per_month(),
            **self._power_fields(probatio.Required(CONF_POWER_PRICE, default=0)),
        }
        now = self.config_entry.options.get(CONF_COMPARISON) or {}
        schema = self.add_suggested_values_to_schema(probatio.Schema(fields), {} if now.get(CONF_TRANSFER_LISTED) else now)
        return self.async_show_form(step_id="comparison_own", data_schema=schema)

    async def async_step_transfer_general(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask the one price of the general transfer."""
        return await self._transfer("transfer_general", user_input, CONF_TRANSFER_PRICE)

    async def async_step_transfer_night(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask the prices of the day and the night."""
        return await self._transfer("transfer_night", user_input, CONF_TRANSFER_PRICE, CONF_TRANSFER_LOW)

    async def async_step_transfer_season(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask the prices of winter days and other times."""
        return await self._transfer("transfer_season", user_input, CONF_TRANSFER_PRICE, CONF_TRANSFER_LOW)

    async def async_step_fault_service(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask the number to call in a neutral fault. That of the chosen company is filled in, if it is known."""
        options = self.config_entry.options
        known = FAULT_SERVICES.get(options.get(CONF_COMPANY) or "")
        errors = {}
        if user_input is not None:
            number = (user_input.get(CONF_FAULT_PHONE) or "").strip()[:30]
            if number and len(digits(number)) < 5:
                errors[CONF_FAULT_PHONE] = "phone"
            else:
                # The number of the company, or nothing when it has none, is not saved, so that it is kept up to date
                same = digits(number) == digits(known.number) if known else not number
                return await self._save({CONF_FAULT_PHONE: None if same else number})
        fields = {probatio.Optional(CONF_FAULT_PHONE): TextSelector(TextSelectorConfig(type=TextSelectorType.TEL))}
        return self.async_show_form(
            step_id="fault_service_listed" if known else "fault_service",
            data_schema=self.add_suggested_values_to_schema(
                probatio.Schema(fields), user_input or {CONF_FAULT_PHONE: fault_number(options)}
            ),
            errors=errors,
            description_placeholders={"company": options[CONF_COMPANY], "source": known.source} if known else None,
        )

    async_step_fault_service_listed = async_step_fault_service

    async def async_step_new_appliances(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask how small an unknown load is worth showing. The meter does not tell apart much smaller ones."""
        if user_input is not None:
            return await self._save(user_input)
        field = probatio.Required(CONF_SMALLEST_NEW, default=DEFAULT_SMALLEST_NEW)
        return self._form("new_appliances", {field: _number("W", 5000, 50, 300)})

    async def async_step_home(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask how the house is heated. Nothing is assumed before the user has answered."""
        if user_input is not None:
            # An emptied field is not sent, so the old area must not stay
            return await self._save({CONF_FLOOR_AREA: None, CONF_ZONE: None, CONF_RENOVATION: None, **user_input})
        heating = SelectSelector(SelectSelectorConfig(options=HEATINGS, translation_key=CONF_HEATING))
        extra = SelectSelector(SelectSelectorConfig(options=EXTRA_HEATS, translation_key=CONF_EXTRA_HEAT))
        water = SelectSelector(SelectSelectorConfig(options=WATERS, translation_key=CONF_WATER))
        zone = SelectSelector(SelectSelectorConfig(options=CLIMATE_ZONES, translation_key=CONF_ZONE))
        return self._form(
            "home",
            {
                probatio.Required(CONF_HEATING): heating,
                probatio.Required(CONF_EXTRA_HEAT, default="none"): extra,
                probatio.Optional(CONF_FLOOR_AREA): _number("m²", 2000, 1, 10),
                probatio.Required(CONF_WATER, default="heating"): water,
                probatio.Optional(CONF_ZONE): zone,
                probatio.Optional(CONF_RENOVATION): DateSelector(),
            },
            dict(self.config_entry.options),
        )

    async def async_step_limits(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask the main fuse and the hourly limit."""
        if user_input is not None:
            return await self._save(user_input)
        return self._form(
            "limits",
            {
                probatio.Required(CONF_FUSE, default=DEFAULT_FUSE): _number("A", 250, 1, 6),
                probatio.Required(CONF_HOUR_LIMIT, default=DEFAULT_HOUR_LIMIT): _number("kW", 100, 0.5, 1),
            },
        )
