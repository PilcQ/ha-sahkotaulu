"""Sensors of a meter."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from homeassistant.components.sensor import (
    RestoreSensor,
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import UnitOfElectricCurrent, UnitOfElectricPotential, UnitOfEnergy, UnitOfPower
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .appliances import ApplianceBook, icon_of, unique_id
from .const import (
    CONF_CONTRACT_END,
    CONF_CURRENT_PHASES,
    CONF_ENERGY_EXPORT,
    CONF_ENERGY_IMPORT,
    CONF_EXTRA_HEAT,
    CONF_FLOOR_AREA,
    CONF_HEATING,
    CONF_POWER_PHASES,
    CONF_RENOVATION,
    CONF_ROLE,
    CONF_SOURCE,
    CONF_VOLTAGE_PHASES,
    CONF_WATER,
    CONF_ZONE,
    ROLE_MAIN,
    ROLE_PRODUCTION,
    SOURCE_COZIFY,
)
from .contract_end import days_left
from .coordinator import SahkotauluConfigEntry, SahkotauluCoordinator, Snapshot
from .entity import SahkotauluEntity
from .learn import Load
from .price import PriceCoordinator, Transfer
from .transfer_tariffs import price_list

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class Description(SensorEntityDescription):
    """A sensor and where its value is."""

    value: Callable[[Snapshot], float | None]


def _power(key: str, value: Callable[[Snapshot], float | None]) -> Description:
    return Description(
        key=key,
        value=value,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfPower.WATT,
        suggested_display_precision=0,
    )


def _amps(key: str, value: Callable[[Snapshot], float | None]) -> Description:
    return Description(
        key=key,
        value=value,
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        suggested_display_precision=1,
    )


def _energy(key: str, value: Callable[[Snapshot], float | None]) -> Description:
    return Description(
        key=key,
        value=value,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        suggested_display_precision=1,
    )


def _volts(key: str, value: Callable[[Snapshot], float | None]) -> Description:
    return Description(
        key=key,
        value=value,
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        suggested_display_precision=1,
    )


def _kilowatts(key: str, value: Callable[[Snapshot], float | None]) -> Description:
    return Description(
        key=key,
        value=value,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfPower.KILO_WATT,
        suggested_display_precision=1,
    )


def _tightest(snapshot: Snapshot) -> float | None:
    # One missing phase may be the tightest one, so the answer needs all three
    if any(value is None for value in snapshot.free):
        return None
    return min(value for value in snapshot.free if value is not None)


def descriptions(data: dict[str, Any]) -> list[Description]:
    """Sensors that this meter can fill. A missing ability makes no entity."""
    role = data[CONF_ROLE]
    cozify = data[CONF_SOURCE] == SOURCE_COZIFY

    def has(*keys: str) -> bool:
        return cozify or all(data.get(key) for key in keys)

    if role != ROLE_MAIN:
        key = "power_production" if role == ROLE_PRODUCTION else "power_consumption"
        result = [_power(key, lambda s: s.reading.power)]
        if has(CONF_ENERGY_IMPORT):
            result.append(_energy(key.replace("power", "energy"), lambda s: s.reading.energy_import))
    else:
        result = [
            _power("power_import", lambda s: s.reading.power_import),
            _power("power_export", lambda s: s.reading.power_export),
            _power("hour_forecast", lambda s: s.hour_forecast),
        ]
        if has(CONF_ENERGY_IMPORT):
            result.append(_energy("energy_import", lambda s: s.reading.energy_import))
        if has(CONF_ENERGY_EXPORT):
            result.append(_energy("energy_export", lambda s: s.reading.energy_export))
        if has(*CONF_CURRENT_PHASES):
            result.append(_amps("free_current", _tightest))
    for n in range(3):
        if has(CONF_POWER_PHASES[n]):
            result.append(_power(f"power_l{n + 1}", lambda s, n=n: s.reading.phase_power[n]))
        if has(CONF_CURRENT_PHASES[n]):
            result.append(_amps(f"current_l{n + 1}", lambda s, n=n: s.reading.current[n]))
            if role == ROLE_MAIN:
                result.append(_amps(f"free_current_l{n + 1}", lambda s, n=n: s.free[n]))
        if has(CONF_VOLTAGE_PHASES[n]):
            result.append(_volts(f"voltage_l{n + 1}", lambda s, n=n: s.reading.voltage[n]))
    return result


async def async_setup_entry(
    hass: HomeAssistant, entry: SahkotauluConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the sensors."""
    coordinator = entry.runtime_data
    entities: list[SensorEntity] = [
        SPECIAL.get(description.key, MeterSensor)(coordinator, description) for description in descriptions(dict(entry.data))
    ]
    if entry.data[CONF_ROLE] == ROLE_MAIN:
        entities.append(MonthPeakSensor(coordinator))
        if coordinator.fee:
            entities += [
                MeterSensor(coordinator, _kilowatts("power_ceiling", lambda s: s.fee.ceiling if s.fee else None)),
                RestOfHourSensor(coordinator, _kilowatts("power_rest_of_hour", lambda s: s.fee.rest if s.fee else None)),
                PowerFeeSensor(coordinator, "power_fee"),
            ]
        if coordinator.prices:
            entities.append(PriceSensor(coordinator, coordinator.prices))
            if coordinator.prices.transfer:
                entities.append(TransferSensor(coordinator, coordinator.prices, coordinator.prices.transfer))
    async_add_entities(entities)
    if book := coordinator.book:

        @callback
        def add(load: Load) -> None:
            async_add_entities([AppliancePower(coordinator, book, load), ApplianceEnergy(coordinator, book, load)])

        for load in book.learner.appliances:
            add(load)
        book.add_sensors = add


class MeterSensor(SahkotauluEntity, SensorEntity):
    """One value of the meter."""

    entity_description: Description
    _unrecorded_attributes = frozenset({"average_so_far"})

    def __init__(self, coordinator: SahkotauluCoordinator, description: Description) -> None:
        """Remember which value."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> float | None:
        """Return the value, or None when the meter did not give it."""
        return self.entity_description.value(self.coordinator.data)


class FreeCurrentSensor(MeterSensor):
    """Free current of the tightest phase."""

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the fuse and whether own production is taken into account."""
        return {"main_fuse": self.coordinator.fuse, "basis": self.coordinator.data.free_basis}


class ForecastSensor(MeterSensor):
    """Where the hourly average is heading, and the running hour of the power fee."""

    _unrecorded_attributes = frozenset(
        {
            "average_so_far",
            "hour_window_label",
            "accumulated_kwh",
            "forecast_real_kw",
            "forecast_weighted_kw",
            "elapsed_minutes",
            "remaining_minutes",
            "threshold_kw",
            "active_billing_ceiling_kw",
            "active_real_ceiling_kw",
            "night_discount_active",
            "night_weight",
            "status_level",
            "required_reduction_kw",
            "forecast_extra_cost_eur",
            "locked_extra_cost_eur",
        }
    )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the limit and the average of the hour so far."""
        average, fee = self.coordinator.data.hour_average, self.coordinator.data.fee
        return {
            **(fee.hour if fee else {}),
            "limit": self.coordinator.hour_limit * 1000,
            "average_so_far": None if average is None else round(average, 1),
        }


class RestOfHourSensor(MeterSensor):
    """Power that the whole home may take for the rest of the hour."""

    _unrecorded_attributes = frozenset({"change_kw"})

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return how much more the home may take than now. Below zero tells how much to cut."""
        fee = self.coordinator.data.fee
        return {"change_kw": fee.change if fee else None}


class PowerFeeSensor(SahkotauluEntity, SensorEntity):
    """The power fee of the month so far. A simulated fee is only in the attributes."""

    _attr_device_class = SensorDeviceClass.MONETARY
    _attr_state_class = SensorStateClass.TOTAL
    _attr_suggested_display_precision = 2
    _unrecorded_attributes = frozenset({"top_hours", "month_peaks", "expires_in_days"})

    def __init__(self, coordinator: SahkotauluCoordinator, key: str) -> None:
        """Use the currency of the home."""
        super().__init__(coordinator, key)
        self._attr_native_unit_of_measurement = coordinator.hass.config.currency

    @property
    def native_value(self) -> float | None:
        """Return the fee."""
        fee = self.coordinator.data.fee
        return fee.fee if fee else None

    @property
    def last_reset(self) -> datetime | None:
        """Return the start of the month."""
        fee = self.coordinator.data.fee
        return fee.month_start if fee else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the terms and the hours that the fee is made of."""
        fee = self.coordinator.data.fee
        return dict(fee.billing) if fee else {}


HOME = (CONF_HEATING, CONF_EXTRA_HEAT, CONF_FLOOR_AREA, CONF_WATER, CONF_ZONE, CONF_RENOVATION)


class ImportSensor(MeterSensor):
    """Power bought from the grid. It also carries what the user has told about the house to the cards."""

    _unrecorded_attributes = frozenset(HOME)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return what the user has told about the house."""
        options = self.coordinator.config_entry.options
        return {key: options[key] for key in HOME if options.get(key) is not None}


SPECIAL: dict[str, type[MeterSensor]] = {
    "free_current": FreeCurrentSensor,
    "hour_forecast": ForecastSensor,
    "power_import": ImportSensor,
}


class PriceSensor(SahkotauluEntity, SensorEntity):
    """Price of bought electricity now."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 4
    _unrecorded_attributes = frozenset({"slots"})

    def __init__(self, coordinator: SahkotauluCoordinator, prices: PriceCoordinator, key: str = "price") -> None:
        """Follow the prices instead of the meter."""
        super().__init__(coordinator, key)
        self._prices = prices

    async def async_added_to_hass(self) -> None:
        """Follow the prices."""
        await super().async_added_to_hass()
        self.async_on_remove(self._prices.async_add_listener(self.async_write_ha_state))

    @callback
    def _handle_coordinator_update(self) -> None:
        """Ignore meter readings: the price does not come from them."""

    @property
    def native_unit_of_measurement(self) -> str:
        """Return the currency of the prices. The first prices may come after the sensor was added."""
        data = self._prices.data
        return f"{data.currency if data else self.coordinator.hass.config.currency}/{UnitOfEnergy.KILO_WATT_HOUR}"

    @property
    def available(self) -> bool:
        """Slots already known stay valid when a fetch fails."""
        return self._prices.price is not None and (self._prices.last_update_success or bool(self._prices.slots))

    @property
    def native_value(self) -> float | None:
        """Return what is paid for a kilowatt-hour."""
        return self._prices.price

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the known price slots, and what the price is made of."""
        prices = self._prices
        return {
            "slots": prices.slots,
            "origin": prices.origin,
            "backup": prices.backup,
            "margin": round(prices.fixed.margin / 100 if prices.fixed else prices.extra, 6),
            "next_price": prices.coming,
            "next_contract": prices.next_contract,
            "company": prices.seller,
            "month_fee": prices.month,
            "contract_end": prices.ends or None,
            "contract_days_left": days_left({CONF_CONTRACT_END: prices.ends}, dt_util.now().date()),
            "contract_changes": prices.changes,
        }


class TransferSensor(PriceSensor):
    """What the network company charges now for a kilowatt-hour, without the electricity tax."""

    def __init__(self, coordinator: SahkotauluCoordinator, prices: PriceCoordinator, transfer: Transfer) -> None:
        """Follow the clock."""
        super().__init__(coordinator, prices, "transfer_price")
        self._transfer = transfer

    @property
    def available(self) -> bool:
        """The transfer is known also when the price of electricity is not."""
        return True

    @property
    def native_value(self) -> float:
        """Return the transfer price."""
        return round(self._transfer.at(dt_util.utcnow().timestamp()), 6)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return what is billed with the transfer."""
        now = self._transfer.in_force(dt_util.utcnow().timestamp())
        checked = {"price_checked": self._prices.typed} if self._prices.typed else {}
        if found := price_list(self._prices.listed):
            checked = {"price_checked": found.checked.isoformat(), "price_list": found.source}
        return {
            "company": self._transfer.company,
            "kind": self._transfer.kind,
            "electricity_tax": round(now.tax, 6),
            "month_fee": now.month,
            **checked,
        }


class MonthPeakSensor(SahkotauluEntity, RestoreSensor):
    """The highest hourly average of the month, from hours measured from start to end."""

    _attr_device_class = SensorDeviceClass.POWER
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfPower.WATT
    _attr_suggested_display_precision = 0

    def __init__(self, coordinator: SahkotauluCoordinator) -> None:
        """Start without a peak."""
        super().__init__(coordinator, "month_peak")
        self._peak: float | None = None
        self._when: datetime | None = None
        self._ran: list[str] | None = None

    async def async_added_to_hass(self) -> None:
        """Bring back this month's peak after a restart."""
        await super().async_added_to_hass()
        state, data = await self.async_get_last_state(), await self.async_get_last_sensor_data()
        when = dt_util.parse_datetime(str(state.attributes.get("hour_start"))) if state else None
        if when and data and isinstance(data.native_value, int | float) and self._this_month(when):
            self._peak, self._when = float(data.native_value), when
            self._ran = state.attributes.get("appliances") if state else None
        self._take()

    @staticmethod
    def _this_month(when: datetime) -> bool:
        local, now = dt_util.as_local(when), dt_util.now()
        return (local.year, local.month) == (now.year, now.month)

    def _take(self) -> None:
        if self._when and not self._this_month(self._when):
            self._peak = self._when = self._ran = None
        for start, watts in self.coordinator.data.finished_hours:
            when = dt_util.utc_from_timestamp(start)
            if self._this_month(when) and (self._peak is None or watts > self._peak):
                self._peak, self._when = round(watts, 1), when
                learner = self.coordinator.learner
                self._ran = learner.ran(start, start + 3600) if learner else None

    @callback
    def _handle_coordinator_update(self) -> None:
        if self.coordinator.last_update_success:
            self._take()
        super()._handle_coordinator_update()

    @property
    def native_value(self) -> float | None:
        """Return the peak in watts."""
        return self._peak

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return when the peak hour began and the ids of the taught appliances that ran in it."""
        return {"hour_start": self._when.isoformat() if self._when else None, "appliances": self._ran}


class ApplianceSensor(SahkotauluEntity, SensorEntity):
    """A value of an appliance that was recognised from the phase powers. It is an estimate."""

    _kind: str

    def __init__(self, coordinator: SahkotauluCoordinator, book: ApplianceBook, load: Load) -> None:
        """Remember the appliance."""
        super().__init__(coordinator, f"appliance_{self._kind}")
        self._book, self._load = book, load
        self._attr_unique_id = unique_id(coordinator, load.id, self._kind)
        self._attr_device_info = book.device(load)

    async def async_added_to_hass(self) -> None:
        """Follow corrections too."""
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(self.hass, self._book.signal, self.async_write_ha_state))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Tell that the value is not measured."""
        return {"estimated": self._load.estimated, "appliance": self._load.name, "background": self._load.muted}


class AppliancePower(ApplianceSensor):
    """Power of a recognised appliance: its usual power while it is on."""

    _kind = "power"
    _attr_name = None  # the main feature of the appliance has the appliance's name
    _attr_device_class = SensorDeviceClass.POWER
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfPower.WATT
    _attr_suggested_display_precision = 0

    @property
    def icon(self) -> str | None:
        """Return the icon, which the user may change in the card."""
        return icon_of(self._load)

    @property
    def native_value(self) -> float | None:
        """Return the power now, or nothing while the user has left the appliance in the background."""
        return None if self._load.muted else round(self._load.power)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Tell also whether it runs, because a thermostat may keep the power at zero for a while."""
        if self._load.muted:
            return super().extra_state_attributes
        needs = self._load.needs
        return {
            **super().extra_state_attributes,
            "running": self._load.since is not None or self._load.paused,
            "phase_watts": needs and [round(w) for w in needs],
        }


class ApplianceEnergy(ApplianceSensor):
    """Energy of a recognised appliance."""

    _kind = "energy"
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_suggested_display_precision = 1

    @property
    def native_value(self) -> float | None:
        """Return the energy so far. A correction may lower it."""
        return None if self._load.muted else round(self._load.kwh, 3)
