"""Any other meter: sensors that Home Assistant already has."""

from __future__ import annotations

import asyncio
import math
from collections.abc import Callable, Mapping
from typing import Any

from homeassistant.const import (
    ATTR_UNIT_OF_MEASUREMENT,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfPower,
)
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_call_later, async_track_state_change_event
from homeassistant.util.unit_conversion import (
    BaseUnitConverter,
    ElectricCurrentConverter,
    ElectricPotentialConverter,
    EnergyConverter,
    PowerConverter,
)

from ..const import (
    CONF_CURRENT_PHASES,
    CONF_ENERGY_EXPORT,
    CONF_ENERGY_IMPORT,
    CONF_POWER,
    CONF_POWER_EXPORT,
    CONF_POWER_PHASES,
    CONF_VOLTAGE_PHASES,
)
from ..models import Phases, Reading
from . import SourceError

SETTLE = 0.3  # the sensors of one reading change together


class EntitySource:
    """Combines the chosen sensors into one meter."""

    manufacturer = None
    model = None
    sw_version = None
    configuration_url = None

    def __init__(self, hass: HomeAssistant, name: str, config: Mapping[str, Any]) -> None:
        """Remember the chosen sensors."""
        self._hass = hass
        self._config = config
        self.name = name

    def _value(self, key: str, converter: type[BaseUnitConverter], unit: str) -> float | None:
        entity_id = self._config.get(key)
        state = self._hass.states.get(entity_id) if entity_id else None
        if state is None:
            return None
        try:
            value = float(state.state)
            value = converter.convert(value, state.attributes.get(ATTR_UNIT_OF_MEASUREMENT), unit)
        except ValueError, TypeError, HomeAssistantError:  # no number or an unknown unit
            return None
        return value if math.isfinite(value) else None

    def _phases(self, keys: tuple[str, str, str], converter: type[BaseUnitConverter], unit: str) -> Phases:
        a, b, c = (self._value(key, converter, unit) for key in keys)
        return (a, b, c)

    async def async_read(self) -> Reading:
        """Read the sensors as they are now."""
        power = self._value(CONF_POWER, PowerConverter, UnitOfPower.WATT)
        if power is None:
            raise SourceError("The power sensor has no value")
        if self._config.get(CONF_POWER_EXPORT):
            sold = self._value(CONF_POWER_EXPORT, PowerConverter, UnitOfPower.WATT)
            if sold is None:
                raise SourceError("The sold power sensor has no value")
            power -= abs(sold)
        return Reading(
            power=power,
            phase_power=self._phases(CONF_POWER_PHASES, PowerConverter, UnitOfPower.WATT),
            current=self._phases(CONF_CURRENT_PHASES, ElectricCurrentConverter, UnitOfElectricCurrent.AMPERE),
            voltage=self._phases(CONF_VOLTAGE_PHASES, ElectricPotentialConverter, UnitOfElectricPotential.VOLT),
            energy_import=self._value(CONF_ENERGY_IMPORT, EnergyConverter, UnitOfEnergy.KILO_WATT_HOUR),
            energy_export=self._value(CONF_ENERGY_EXPORT, EnergyConverter, UnitOfEnergy.KILO_WATT_HOUR),
        )

    async def async_recent_power(self) -> tuple[list[tuple[float, float]], float]:
        """Sensors have no history of their own here."""
        return [], 10.0

    async def async_listen(self, on_reading: Callable[[Reading], None]) -> None:
        """Report when the sensors change."""
        changed = asyncio.Event()
        cancel_timer: Callable[[], None] | None = None

        @callback
        def settled(_now: Any) -> None:
            nonlocal cancel_timer
            cancel_timer = None
            changed.set()

        @callback
        def on_change(_event: Event) -> None:
            nonlocal cancel_timer
            if cancel_timer is None:
                cancel_timer = async_call_later(self._hass, SETTLE, settled)

        entity_ids = [v for v in self._config.values() if isinstance(v, str) and v.startswith("sensor.")]
        stop = async_track_state_change_event(self._hass, entity_ids, on_change)
        try:
            while True:
                await changed.wait()
                changed.clear()
                try:
                    reading = await self.async_read()
                except SourceError:
                    continue  # the next poll marks the meter unavailable
                on_reading(reading)
        finally:
            stop()
            if cancel_timer:
                cancel_timer()
