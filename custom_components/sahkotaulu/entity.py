"""What every entity shares."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import SahkotauluCoordinator


class SahkotauluEntity(CoordinatorEntity[SahkotauluCoordinator]):
    """An entity of one meter."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: SahkotauluCoordinator, key: str) -> None:
        """Tie the entity to the meter's device."""
        super().__init__(coordinator)
        entry, source = coordinator.config_entry, coordinator.source
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry.unique_id or entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id or entry.entry_id)},
            name=entry.title,
            manufacturer=source.manufacturer,
            model=source.model,
            sw_version=source.sw_version,
            configuration_url=source.configuration_url,
        )
