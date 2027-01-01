"""Warnings about a lasting overload and a broken neutral."""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CONF_COMPANY, CONF_CURRENT_PHASES, CONF_ROLE, CONF_SOURCE, ROLE_MAIN, SOURCE_COZIFY
from .coordinator import SahkotauluConfigEntry
from .entity import SahkotauluEntity
from .fault_services import fault_number, has_voltages

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant, entry: SahkotauluConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the warnings that the meter can support."""
    if entry.data[CONF_ROLE] != ROLE_MAIN:
        return

    entities: list[BinarySensorEntity] = []
    if entry.data[CONF_SOURCE] == SOURCE_COZIFY or all(entry.data.get(key) for key in CONF_CURRENT_PHASES):
        entities.append(FuseOverload(entry.runtime_data, "fuse_overload"))
    if has_voltages(entry):
        entities.append(NeutralFault(entry.runtime_data, "neutral_fault"))
    if entry.runtime_data.fee:
        entities.append(PowerFeeCut(entry.runtime_data, "power_fee_cut"))
    async_add_entities(entities)


class FuseOverload(SahkotauluEntity, BinarySensorEntity):
    """On when a phase has been above the main fuse for a minute."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    @property
    def is_on(self) -> bool | None:
        """Return None when no phase is over and one is unknown."""
        return self.coordinator.data.overload


class PowerFeeCut(SahkotauluEntity, BinarySensorEntity):
    """On when the hour is going over the ceiling of the power fee."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _unrecorded_attributes = frozenset({"forecast_kw", "ceiling_kw", "remaining_minutes", "extra_cost_eur", "simulated"})

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Tell the blueprint of the phone notification what is happening."""
        if (fee := self.coordinator.data.fee) is None:
            return None
        return {
            "forecast_kw": fee.hour["forecast_real_kw"],
            "ceiling_kw": fee.ceiling,
            "remaining_minutes": fee.hour["remaining_minutes"],
            "extra_cost_eur": fee.hour["forecast_extra_cost_eur"],
            "simulated": fee.billing["shadow_mode"],
        }

    @property
    def is_on(self) -> bool | None:
        """Return None when the hour is not known."""
        fee = self.coordinator.data.fee
        return fee.cut if fee else None


class NeutralFault(SahkotauluEntity, BinarySensorEntity):
    """On when the voltages look like the neutral conductor is broken."""

    _attr_device_class = BinarySensorDeviceClass.SAFETY
    _unrecorded_attributes = frozenset({"grid_company", "fault_service_number"})

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Tell the voltage card and the blueprint whom to call."""
        options = self.coordinator.config_entry.options
        return {
            "grid_company": options.get(CONF_COMPANY) or None,
            "fault_service_number": fault_number(options) or None,
        }

    @property
    def is_on(self) -> bool | None:
        """Return None when a voltage is unknown."""
        return self.coordinator.data.neutral_fault
