"""Keeps what is learned about appliances and talks with the card."""

from __future__ import annotations

import time
from collections.abc import Callable
from math import isfinite
from typing import Any

import probatio
from homeassistant.components import websocket_api
from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import (
    ATTR_DEVICE_CLASS,
    ATTR_UNIT_OF_MEASUREMENT,
    EVENT_HOMEASSISTANT_STOP,
    STATE_ON,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
    UnitOfPower,
)
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect, async_dispatcher_send
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util
from homeassistant.util.unit_conversion import PowerConverter

from .const import (
    CONF_POWER_PHASES,
    CONF_ROLE,
    CONF_SMALLEST_NEW,
    CONF_SOURCE,
    DEFAULT_SMALLEST_NEW,
    DOMAIN,
    ROLE_MAIN,
    SOURCE_COZIFY,
)
from .coordinator import SahkotauluConfigEntry, SahkotauluCoordinator
from .entity import meter_device
from .learn import Learner, Load, guess
from .meters import Match, MeterWatch
from .storage import WRONG_SHAPE, async_forget_copy, async_set_aside

VERSION = 1
SAVE_SOON, SAVE_LATER = 10, 300  # seconds
TELL_ENERGY = 30  # seconds between telling the cards how the energy grows
LOOK_AGAIN = 300  # seconds between looking for new power meters
NOTE_MAX = 500  # characters
WATTS = probatio.All(probatio.Coerce(float), probatio.Range(min=1, max=30000))
NAME = probatio.All(str, str.strip, probatio.Length(min=1, max=60))
NOTE = probatio.All(str, str.strip, probatio.Length(max=NOTE_MAX))


def can_learn(entry: SahkotauluConfigEntry) -> bool:
    """Recognising needs the power of every phase of the whole home."""
    if entry.data[CONF_ROLE] != ROLE_MAIN:
        return False
    return entry.data[CONF_SOURCE] == SOURCE_COZIFY or all(entry.data.get(key) for key in CONF_POWER_PHASES)


def _store(hass: HomeAssistant, entry_id: str) -> Store[dict[str, Any]]:
    return Store(hass, VERSION, f"{DOMAIN}.{entry_id}")


async def async_forget_all(hass: HomeAssistant, entry_id: str) -> None:
    """Remove the stored appliances of a removed meter."""
    store = _store(hass, entry_id)
    await store.async_remove()
    await async_forget_copy(hass, store.key)


# The first match wins, so the words that are a part of another name come last
ICONS = {
    "mdi:pizza": ("pizza",),
    "mdi:pine-tree": ("joulu", "christmas"),
    "mdi:post-lamp": ("pihaval", "ulkoval", "outdoor light", "garden light"),
    "mdi:hanger": ("kuivauskaap", "drying cabinet"),
    "mdi:barley": ("vilja", "grain"),
    "mdi:robot-industrial": ("lypsy", "milking"),
    "mdi:robot-mower": ("ruohonleik", "mower"),
    "mdi:snowflake-melt": ("sulatuskaap", "heating cable"),
    "mdi:water-minus": ("ilmankuiva", "dehumidif"),
    "mdi:radiator": ("kiuas", "sauna"),
    "mdi:water-boiler": ("varaaja", "lämminves", "water heater", "boiler"),
    "mdi:air-conditioner": ("ilmalämpöp", "air condition"),
    "mdi:heat-pump": ("lämpöpump", "heat pump"),
    "mdi:microwave": ("mikro", "microwave"),
    "mdi:stove": ("liesi", "hella", "levy", "uuni", "keittotaso", "cooker", "oven", "stove", "hob"),
    "mdi:lightbulb-group": ("valais", "valot", "lamp", "light"),
    "mdi:television": ("viihde", "entertain", "tv"),
    "mdi:coffee-maker": ("kahvi", "coffee", "espresso"),
    "mdi:kettle": ("keitin", "kettle"),
    "mdi:dishwasher": ("astianpesu", "tiski", "dishwasher"),
    "mdi:washing-machine": ("pyykin", "pesukone", "washing"),
    "mdi:hair-dryer": ("hius", "hair"),
    "mdi:tumble-dryer": ("kuivaus", "dryer"),
    "mdi:fridge": ("jääkaap", "fridge"),
    "mdi:snowflake": ("pakast", "freezer"),
    "mdi:toaster-oven": ("paahdin", "toaster"),
    "mdi:robot-vacuum": ("robotti-imuri", "robotti imuri", "imurirobotti", "robot vacuum"),
    "mdi:vacuum": ("imuri", "vacuum"),
    "mdi:heating-coil": ("lattialämm", "floor heat"),
    "mdi:radiator-disabled": ("patteri", "radiator"),
    "mdi:bathtub": ("poreamme", "whirlpool bath"),
    "mdi:pool": ("uima-al", "swimming pool"),
    "mdi:grill": ("grill",),
    "mdi:hvac": ("ilmanvaihto", "ventilation"),
    "mdi:water-pump": ("vesipump", "water pump"),
    "mdi:theater": ("kotiteat", "home theat"),
    "mdi:router-network": ("verkkolait", "reititin", "router", "network"),
    "mdi:circular-saw": ("sähkötyökalu", "power tool"),
    "mdi:flare": ("hitsaus", "welder", "welding"),
    "mdi:fence-electric": ("paimen", "fence"),
    "mdi:tractor": ("traktori", "tractor"),
    "mdi:cow": ("maatila", "farm"),
    "mdi:ev-station": ("latausas", "charging station"),
    "mdi:car-electric": ("auto", "lataus", "car", "charg"),
    "mdi:home-battery": ("akku", "battery"),
}


def icon_of(load: Load) -> str | None:
    """Return the icon that the user chose, or one that fits the name."""
    name = (load.name or "").lower()
    return load.icon or next((icon for icon, words in ICONS.items() if any(word in name for word in words)), None)


def _same_name(one: str, other: str) -> bool:
    """Tell whether all words of one name are in the other."""
    a, b = set(one.lower().split()), set(other.lower().split())
    return a <= b or b <= a


def _energy(load: Load, now: float) -> tuple[float | None, float | None]:
    """Return the kilowatt-hours of the run and of the day as the card shows them."""
    used, today = load.spent(now), load.today
    return None if used is None else round(used, 2), None if today is None else round(today, 2)


class ApplianceBook:
    """The learner of one meter with its storage and sensors."""

    def __init__(self, hass: HomeAssistant, coordinator: SahkotauluCoordinator) -> None:
        """Start empty."""
        self.hass = hass
        self.coordinator = coordinator
        self.learner = Learner()
        self.learner.smallest = coordinator.config_entry.options.get(CONF_SMALLEST_NEW, DEFAULT_SMALLEST_NEW)
        self.signal = f"{DOMAIN}_{coordinator.config_entry.entry_id}_appliances"
        self.add_sensors: Callable[[Load], None] | None = None
        self._store = _store(hass, coordinator.config_entry.entry_id)
        self._saved = 0.0
        self._shown: list[float] = []
        self._energy: list[tuple[float | None, float | None]] = []
        self._told = 0.0
        self._day: str | None = None
        self._found = 0.0
        self._strangers: list[tuple[str, bool]] = []
        self.meters = MeterWatch()
        self._meters: list[str] = []
        self._looked = 0.0

    async def async_start(self) -> None:
        """Load what is known and begin to learn."""
        readable = True
        if data := await self._store.async_load():
            try:
                self.learner.restore(data, time.time())
                self.meters.restore(data.get("meters", {}))
                self._day = data.get("day")
            except WRONG_SHAPE:
                await async_set_aside(self.hass, self._store.key, data)
                smallest, self.learner, self.meters = self.learner.smallest, Learner(), MeterWatch()
                self.learner.smallest = smallest
                readable = False
        if readable:  # otherwise the sensors of every appliance would be removed
            self._drop_strays()
        self.learner.read = self._read
        self.coordinator.learner = self.learner
        self.coordinator.on_learned = self.changed
        entry = self.coordinator.config_entry
        entry.async_on_unload(self.coordinator.async_add_listener(self._keep))
        entry.async_on_unload(self.hass.bus.async_listen(EVENT_HOMEASSISTANT_STOP, self._stopping))

    async def _stopping(self, event: Event) -> None:
        """Store the run that goes on, because a restart does not unload the entry."""
        await self.async_save()

    @callback
    def _drop_strays(self) -> None:
        """Remove sensors whose appliance is no longer stored, such as after restoring a backup."""
        registry = er.async_get(self.hass)
        known = {unique_id(self.coordinator, a.id, kind) for a in self.learner.appliances for kind in ("power", "energy")}
        for item in er.async_entries_for_config_entry(registry, self.coordinator.config_entry.entry_id):
            if (item.translation_key or "").startswith("appliance_") and item.unique_id not in known:
                registry.async_remove(item.entity_id)
        devices, meter = dr.async_get(self.hass), meter_device(self.coordinator)["identifiers"]
        own = meter.union(*(appliance_device(self.coordinator, a.id) for a in self.learner.appliances))
        for device in dr.async_entries_for_config_entry(devices, self.coordinator.config_entry.entry_id):
            if not device.identifiers & own:
                devices.async_remove_device(device.id)

    def _free_meters(self) -> list[str]:
        """Return the power sensors that are not part of an appliance yet."""
        registry = er.async_get(self.hass)
        taken = {part.entity for load in self.learner.appliances for part in load.parts}
        found = []
        for state in self.hass.states.async_all("sensor"):
            item = registry.async_get(state.entity_id)
            own = item is not None and (item.platform == DOMAIN or item.hidden_by is not None)
            if (
                state.attributes.get(ATTR_DEVICE_CLASS) == SensorDeviceClass.POWER
                and not own
                and state.entity_id not in taken
            ):
                found.append(state.entity_id)
        return found

    def _comparable(self) -> dict[str, Load]:
        """Return what is recognised from the meter of the home and could have a meter of its own."""
        learner = self.learner
        leaves = [leaf for load in learner.appliances if not load.muted for leaf in load.leaves]
        strange = [f for f in learner.findings if not f.muted and not f.hidden and f.total >= learner.smallest]
        return {load.id: load for load in (*leaves, *strange)}

    @callback
    def _compare_meters(self) -> None:
        """Look whether an own meter in Home Assistant tells of the same run as the meter of the home."""
        now, data = time.time(), self.coordinator.data
        if now - self._looked >= LOOK_AGAIN:
            self._looked, self._meters = now, self._free_meters()
        if data is None:
            return
        watts = [power for power in data.reading.phase_power if power is not None]
        powers = {entity: self._read(Load((0.0, 0.0, 0.0), entity=entity)) for entity in self._meters}
        self.meters.add(now, powers, (*watts, sum(watts)))
        if self.meters.check(now, [(load.id, load.total, load.runs) for load in self._comparable().values()]):
            self._save()
            async_notify(self.hass)

    def _offer(self) -> tuple[Match, Load] | None:
        """Return the meter that the user could link, and the load whose run it measured."""
        loads = self._comparable()
        match = self.meters.best({load.id: load.total for load in loads.values()})
        return (match, loads[match.load]) if match and match.entity in self._meters else None

    def _meter_name(self, entity_id: str) -> str:
        """Name an appliance after the device of its meter, without the maker's name."""
        state = self.hass.states.get(entity_id)
        name = state.name if state else entity_id
        registry = er.async_get(self.hass)
        item = registry.async_get(entity_id)
        device = dr.async_get(self.hass).async_get(item.device_id) if item and item.device_id else None
        if device and (whole := device.name_by_user or device.name):
            others = er.async_entries_for_device(registry, device.id)
            if sum(e.entity_id in self._meters for e in others) == 1:  # not one channel of many
                name = whole
        maker = (device.manufacturer or "") if device else ""
        if maker and name.lower().startswith(f"{maker.lower()} "):
            name = name[len(maker) :]
        name = name.strip()[:60].strip() or entity_id[:60]
        return name[0].upper() + name[1:]

    def _meter_state(self) -> dict[str, Any] | None:
        """Return the meter that the card offers to link."""
        if (offer := self._offer()) is None:
            return None
        match, load = offer
        name, owner = self._meter_name(match.entity), self.learner.owner(load)
        known = load.name or (owner.name if owner else None)
        return {
            "entity": match.entity,
            "name": name,
            "icon": icon_of(Load((0.0, 0.0, 0.0), name=name)),
            "now": self._read(Load((0.0, 0.0, 0.0), entity=match.entity)),
            "load": load.id,
            "known": known,
            "load_watts": load.total,
            "watts": match.watts,
            "run": [match.start, match.length],
            "metered": [match.metered_start, match.metered_length],
            "same": known is not None and _same_name(name, known),
        }

    def _link(self, action: str, load: Load, entity: str | None) -> tuple[bool, Load | None]:
        """Answer the offer. Returns whether it was possible and an appliance that was made."""
        offer, new = self._offer(), None
        if offer is None or offer[1] is not load or offer[0].entity != entity:
            return False, None
        strange = load in self.learner.findings
        if action == "link_same" and strange:
            return False, None
        if action == "link":
            new = self.learner.gather(self._meter_name(entity), {entity: None})
            if strange:
                self.learner.findings.remove(load)  # it is this appliance
        elif action == "link_same":
            self.learner.measure(load, entity)
        self.meters.settle(entity, load.id, action != "not_same")
        self._looked = 0.0
        self._meters = self._free_meters()
        return True, new

    def device(self, load: Load) -> DeviceInfo:
        """Return the device of an appliance. It is behind the meter, whose device must be there first."""
        meter = dr.async_get(self.hass).async_get_or_create(
            config_entry_id=self.coordinator.config_entry.entry_id, **meter_device(self.coordinator)
        )
        return DeviceInfo(
            identifiers=appliance_device(self.coordinator, load.id),
            name=load.name,
            manufacturer="Sähkötaulu",
            via_device_id=meter.id,
        )

    def _read(self, part: Load) -> float | None:
        """Return the power of an entity in watts. A light or a switch uses the power that the user gave."""
        state = self.hass.states.get(part.entity or "")
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return None
        if part.rated is not None:
            level = state.attributes.get("brightness")
            return (part.rated * (level / 255 if level is not None else 1.0)) if state.state == STATE_ON else 0.0
        try:
            power = PowerConverter.convert(
                float(state.state), state.attributes.get(ATTR_UNIT_OF_MEASUREMENT), UnitOfPower.WATT
            )
        except HomeAssistantError, ValueError:
            return None
        return max(0.0, power) if isfinite(power) else None

    @callback
    def _new_day(self) -> None:
        """Remember the energy of each appliance when the day changes."""
        today = dt_util.now().date().isoformat()
        if today == self._day:
            return
        if self._day is not None:  # otherwise nobody knows what was used before this
            for load in self.learner.appliances:
                load.dawn = load.kwh
        self._day = today
        self._save()

    @callback
    def _keep(self) -> None:
        """Store the growing energy now and then, and show the cards what the entities use."""
        self._new_day()
        now = time.time()
        energy = [_energy(load, now) for load in self.learner.appliances]
        if energy != self._energy and now - self._told >= TELL_ENERGY:
            self._energy, self._told = energy, now
            async_notify(self.hass)
        shown = [round(part.measured or 0, -1) for load in self.learner.appliances for part in load.parts if part.entity]
        if shown != self._shown:
            self._shown = shown
            async_notify(self.hass)
        strangers = [(load.id, load.since is None) for load in self.learner.strangers(time.time())]
        if strangers != self._strangers:
            self._strangers = strangers
            async_notify(self.hass)
        self._compare_meters()
        found = sum(load.runs[-1][0] for load in self.learner.findings if load.runs)
        if found != self._found:  # an unknown load has run
            self._found = found
            self._save()
        if time.time() - self._saved > SAVE_LATER and any(load.since for load in self.learner.appliances):
            self._save()

    def _stored(self) -> dict[str, Any]:
        return {**self.learner.as_dict(), "meters": self.meters.as_dict(), "day": self._day}

    @callback
    def _save(self) -> None:
        self._saved = time.time()
        self._store.async_delay_save(self._stored, SAVE_SOON)

    async def async_save(self) -> None:
        """Store at once, before the entry is loaded again."""
        await self._store.async_save(self._stored())

    @callback
    def changed(self) -> None:
        """Store and tell the cards."""
        self._save()
        async_dispatcher_send(self.hass, self.signal)
        async_notify(self.hass)

    def state(self) -> dict[str, Any]:
        """Return what the card shows."""
        zone, now = dt_util.get_default_time_zone(), time.time()
        entities = er.async_get(self.hass)

        def entity(load: Load, kind: str) -> str | None:
            return entities.async_get_entity_id("sensor", DOMAIN, unique_id(self.coordinator, load.id, kind))

        lesson = self.learner.lesson
        return {
            "appliances": [
                {
                    "id": load.id,
                    "name": load.name,
                    "icon": icon_of(load),
                    "own_icon": load.icon is not None,
                    "note": load.note,
                    "watts": load.watts,
                    "since": load.since,
                    "power": entity(load, "power"),
                    "energy": entity(load, "energy"),
                    "similar": self.learner.mixed(load),
                    "swap": (swap := self.learner.swap_to(load)) and swap[0].id,
                    "now": load.power,
                    "paused": load.paused or (load.since is not None and load.power < 1),
                    "used": _energy(load, now)[0],
                    "today": _energy(load, now)[1],
                    "total": load.total,
                    "runs": load.runs,
                    "estimated": load.estimated,
                    "parts": [
                        {
                            "id": part.id,
                            "name": part.name,
                            "watts": part.watts,
                            "on": part.since is not None,
                            "entity": part.entity,
                            "rated": part.rated,
                            "now": part.measured,
                        }
                        for part in load.parts
                    ],
                }
                for load in self.learner.appliances
                if not load.muted
            ],
            "background": [
                {"id": load.id, "name": load.name, "watts": load.watts, "parts": len(load.parts)}
                for load in self.learner.background
            ],
            "questions": [
                {
                    "id": load.id,
                    "watts": load.watts,
                    "runs": load.runs,
                    "guess": guess(load, zone),
                    "part_of": (whole := self.learner.part_of(load)) and {"id": whole.id, "name": whole.name},
                }
                for load in self.learner.questions(zone)
            ],
            "strangers": [load.id for load in self.learner.strangers(now)],
            "unknown": [
                {
                    "id": load.id,
                    "watts": load.watts,
                    "total": load.total,
                    "since": load.since,
                    "runs": load.runs,
                    "hidden": load.hidden,
                }
                for load in self.learner.findings
                if not load.muted and load.total >= self.learner.smallest and (load.runs or load.since is not None)
            ],
            "meter": self._meter_state(),
            "smallest": self.learner.smallest,
            "lesson": lesson
            and {
                "name": lesson.name,
                "watts": lesson.watts,
                "expired": lesson.expired(now),
                "similar": self.learner.similar(lesson.watts) if lesson.watts else None,
                "parts": None
                if lesson.parts is None
                else [
                    {
                        "watts": part.watts,
                        "on": part.since is not None,
                        "similar": self.learner.similar(part.watts, lesson.load_id),
                    }
                    for part in lesson.parts
                ],
                "first": len(more.leaves) + 1 if (more := self.learner.find(lesson.load_id or "")) else 1,
                "familiar": lesson.familiar,
            },
        }

    @callback
    def act(
        self,
        action: str,
        load_id: str | None,
        name: str | None,
        parts: bool = False,
        to: str | None = None,
        entities: dict[str, float | None] | None = None,
        icon: str | None = None,
        watts: float | None = None,
        note: str | None = None,
    ) -> bool:
        """Do what the user asked. Return False when it is not possible."""
        learner = self.learner
        new: Load | None = None
        if action == "teach" and name:
            learner.teach(name, time.time(), parts)
        elif action == "go_on":
            if not learner.go_on(time.time()):
                return False
        elif action == "confirm":
            before = list(learner.appliances)
            load = learner.confirm()
            if load is None:
                return False
            new = None if any(load is old for old in before) else load
        elif action == "gather" and entities and (name or load_id):
            whole = learner.find(load_id) if load_id else None
            if load_id and (whole is None or whole not in learner.appliances):
                return False
            load = learner.gather(name or "", entities, whole)
            if load is None:
                return False
            new = load if whole is None else None
        elif action == "cancel":
            learner.lesson = None
        else:
            load = learner.find(load_id or "")
            if load is None:
                return False
            known = load in learner.appliances
            owner = learner.owner(load)
            if action in ("link", "link_same", "not_same"):
                done, new = self._link(action, load, to)
                if not done:
                    return False
            elif action == "name" and name and not known and owner is None:
                new = learner.name(load.id, name)
            elif action == "add_parts" and known:
                learner.teach(load.name or "", time.time(), parts=True, load_id=load.id)
            elif action == "join" and owner is None and (whole := learner.find(to or "")):
                if not learner.join(load, whole):
                    return False
                if known:
                    self._remove_sensors(load)
            elif action == "merge" and owner is None and (same := learner.find(to or "")):
                if not learner.merge(load, same):
                    return False
            elif action == "swap" and known and (other := learner.find(to or "")):
                if not learner.swap(load, other):
                    return False
            elif action == "rate" and watts and load.rated is not None:
                load.rated = watts
                load.measured = self._read(load)
            elif action == "rename" and name and owner:
                load.name = name
            elif action == "forget" and owner and len(owner.parts) > 1:
                owner.parts.remove(load)
                owner.follow(time.time())
            elif action == "ignore" and not known and owner is None:
                load.hidden = True
            elif action in ("mute", "unmute") and owner is None:
                learner.mute(load, action == "mute")
            elif action == "rename" and name and known:
                load.name = name
                self.hass.config_entries.async_schedule_reload(self.coordinator.config_entry.entry_id)
            elif action == "icon" and known:
                load.icon = icon
            elif action == "note" and known:
                load.note = note or None  # an empty note removes it
            elif action == "wrong" and known:
                learner.wrong(load)
            elif action == "forget" and load in learner.findings:
                learner.findings.remove(load)  # it starts from the beginning if it runs again
            elif action == "forget" and known:
                learner.appliances.remove(load)
                self._remove_sensors(load)
            else:
                return False
        if new and self.add_sensors:
            self.add_sensors(new)
        self.changed()
        return True

    @callback
    def _remove_sensors(self, load: Load) -> None:
        registry = er.async_get(self.hass)
        for kind in ("power", "energy"):
            if entity_id := registry.async_get_entity_id("sensor", DOMAIN, unique_id(self.coordinator, load.id, kind)):
                registry.async_remove(entity_id)
        devices = dr.async_get(self.hass)
        for device in dr.async_entries_for_config_entry(devices, self.coordinator.config_entry.entry_id):
            if device.identifiers & appliance_device(self.coordinator, load.id):
                devices.async_remove_device(device.id)


def appliance_device(coordinator: SahkotauluCoordinator, load_id: str) -> set[tuple[str, str]]:
    """Return the identifiers of an appliance's device."""
    entry = coordinator.config_entry
    return {(DOMAIN, f"{entry.unique_id or entry.entry_id}_appliance_{load_id}")}


def unique_id(coordinator: SahkotauluCoordinator, load_id: str, kind: str) -> str:
    """Return the unique id of an appliance's sensor."""
    entry = coordinator.config_entry
    return f"{entry.unique_id or entry.entry_id}_appliance_{load_id}_{kind}"


def _entry(hass: HomeAssistant, device_id: str) -> SahkotauluConfigEntry | None:
    device = dr.async_get(hass).async_get(device_id)
    entry = hass.config_entries.async_get_entry(device.config_entry_id) if device else None
    return entry if entry and entry.domain == DOMAIN else None


@callback
def async_notify(hass: HomeAssistant) -> None:
    """Tell the open cards that something changed."""
    async_dispatcher_send(hass, f"{DOMAIN}_appliances")


@websocket_api.websocket_command(
    {probatio.Required("type"): "sahkotaulu/appliances/subscribe", probatio.Required("device_id"): str}
)
@callback
def ws_subscribe(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Send the appliances now and after every change. Null means that this meter cannot learn."""
    device_id = msg["device_id"]

    @callback
    def send() -> None:
        # Asked every time, because renaming loads the meter again
        entry = _entry(hass, device_id)
        coordinator: SahkotauluCoordinator | None = getattr(entry, "runtime_data", None)
        if coordinator is None:
            return  # not read yet: the end of the setup tells again
        state = coordinator.book.state() if coordinator.book else None
        connection.send_message(websocket_api.event_message(msg["id"], state))

    connection.subscriptions[msg["id"]] = async_dispatcher_connect(hass, f"{DOMAIN}_appliances", send)
    connection.send_result(msg["id"])
    send()


@websocket_api.websocket_command(
    {
        probatio.Required("type"): "sahkotaulu/appliances/act",
        probatio.Required("device_id"): str,
        probatio.Required("action"): probatio.In(
            [
                "teach",
                "go_on",
                "confirm",
                "cancel",
                "name",
                "ignore",
                "rename",
                "icon",
                "note",
                "mute",
                "unmute",
                "wrong",
                "forget",
                "add_parts",
                "join",
                "merge",
                "swap",
                "gather",
                "link",
                "link_same",
                "not_same",
                "rate",
            ]
        ),
        probatio.Optional("load_id"): str,
        probatio.Optional("name"): NAME,
        probatio.Optional("parts", default=False): bool,
        probatio.Optional("to"): str,
        probatio.Optional("icon"): cv.icon,
        probatio.Optional("note"): NOTE,
        probatio.Optional("watts"): WATTS,
        probatio.Optional("entities"): {cv.entity_domain(["sensor", "light", "switch"]): probatio.Any(None, WATTS)},
    }
)
@websocket_api.require_admin
@callback
def ws_act(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Change what is known about appliances."""
    entry = _entry(hass, msg["device_id"])
    book = entry.runtime_data.book if entry and entry.state is ConfigEntryState.LOADED else None
    if book is None or not book.act(
        msg["action"],
        msg.get("load_id"),
        msg.get("name"),
        msg["parts"],
        msg.get("to"),
        msg.get("entities"),
        msg.get("icon"),
        msg.get("watts"),
        msg.get("note"),
    ):
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Nothing to change")
        return
    connection.send_result(msg["id"])


@callback
def async_register(hass: HomeAssistant) -> None:
    """Register the commands of the card."""
    websocket_api.async_register_command(hass, ws_subscribe)
    websocket_api.async_register_command(hass, ws_act)
