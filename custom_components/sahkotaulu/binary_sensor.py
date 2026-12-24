"""Warning that a phase takes more than the main fuse is rated for."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CONF_CURRENT_PHASES, CONF_ROLE, CONF_SOURCE, ROLE_MAIN, SOURCE_COZIFY
from .coordinator import SahkotauluConfigEntry
from .entity import SahkotauluEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant, entry: SahkotauluConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the warning when the meter measures currents."""
    measures = entry.data[CONF_SOURCE] == SOURCE_COZIFY or all(entry.data.get(k) for k in CONF_CURRENT_PHASES)
    if entry.data[CONF_ROLE] == ROLE_MAIN and measures:
        async_add_entities([FuseOverload(entry.runtime_data, "fuse_overload")])


class FuseOverload(SahkotauluEntity, BinarySensorEntity):
    """On when any phase is above the main fuse."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    @property
    def is_on(self) -> bool | None:
        """Return None only when no phase is over and one is unknown."""
        currents = self.coordinator.data.reading.current
        if any(amps is not None and abs(amps) > self.coordinator.fuse for amps in currents):
            return True
        return None if None in currents else False
