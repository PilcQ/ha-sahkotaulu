"""Warnings about a lasting overload and a broken neutral."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CONF_CURRENT_PHASES, CONF_ROLE, CONF_SOURCE, CONF_VOLTAGE_PHASES, ROLE_MAIN, SOURCE_COZIFY
from .coordinator import SahkotauluConfigEntry
from .entity import SahkotauluEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant, entry: SahkotauluConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the warnings that the meter can support."""
    if entry.data[CONF_ROLE] != ROLE_MAIN:
        return

    def measures(keys: tuple[str, ...]) -> bool:
        return entry.data[CONF_SOURCE] == SOURCE_COZIFY or all(entry.data.get(key) for key in keys)

    entities: list[BinarySensorEntity] = []
    if measures(CONF_CURRENT_PHASES):
        entities.append(FuseOverload(entry.runtime_data, "fuse_overload"))
    if measures(CONF_VOLTAGE_PHASES):
        entities.append(NeutralFault(entry.runtime_data, "neutral_fault"))
    async_add_entities(entities)


class FuseOverload(SahkotauluEntity, BinarySensorEntity):
    """On when a phase has been above the main fuse for a minute."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    @property
    def is_on(self) -> bool | None:
        """Return None when no phase is over and one is unknown."""
        return self.coordinator.data.overload


class NeutralFault(SahkotauluEntity, BinarySensorEntity):
    """On when the voltages look like the neutral conductor is broken."""

    _attr_device_class = BinarySensorDeviceClass.SAFETY

    @property
    def is_on(self) -> bool | None:
        """Return None when a voltage is unknown."""
        return self.coordinator.data.neutral_fault
