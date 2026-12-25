"""Keeps what is learned about appliances and talks with the card."""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import Any

import probatio
from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_connect, async_dispatcher_send
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import CONF_POWER_PHASES, CONF_ROLE, CONF_SOURCE, DOMAIN, ROLE_MAIN, SOURCE_COZIFY
from .coordinator import SahkotauluConfigEntry, SahkotauluCoordinator
from .learn import Learner, Load, guess

VERSION = 1
SAVE_SOON, SAVE_LATER = 10, 300  # seconds
NAME = probatio.All(str, str.strip, probatio.Length(min=1, max=60))


def can_learn(entry: SahkotauluConfigEntry) -> bool:
    """Recognising needs the power of every phase of the whole home."""
    if entry.data[CONF_ROLE] != ROLE_MAIN:
        return False
    return entry.data[CONF_SOURCE] == SOURCE_COZIFY or all(entry.data.get(key) for key in CONF_POWER_PHASES)


def _store(hass: HomeAssistant, entry_id: str) -> Store[dict[str, Any]]:
    return Store(hass, VERSION, f"{DOMAIN}.{entry_id}")


async def async_forget_all(hass: HomeAssistant, entry_id: str) -> None:
    """Remove the stored appliances of a removed meter."""
    await _store(hass, entry_id).async_remove()


class ApplianceBook:
    """The learner of one meter with its storage and sensors."""

    def __init__(self, hass: HomeAssistant, coordinator: SahkotauluCoordinator) -> None:
        """Start empty."""
        self.hass = hass
        self.coordinator = coordinator
        self.learner = Learner()
        self.signal = f"{DOMAIN}_{coordinator.config_entry.entry_id}_appliances"
        self.add_sensors: Callable[[Load], None] | None = None
        self._store = _store(hass, coordinator.config_entry.entry_id)
        self._saved = 0.0

    async def async_start(self) -> None:
        """Load what is known and begin to learn."""
        if data := await self._store.async_load():
            self.learner.restore(data, time.time())
        self._drop_strays()
        self.coordinator.learner = self.learner
        self.coordinator.on_learned = self.changed
        self.coordinator.config_entry.async_on_unload(self.coordinator.async_add_listener(self._keep))

    @callback
    def _drop_strays(self) -> None:
        """Remove sensors whose appliance is no longer stored, such as after restoring a backup."""
        registry = er.async_get(self.hass)
        known = {unique_id(self.coordinator, a.id, kind) for a in self.learner.appliances for kind in ("power", "energy")}
        for item in er.async_entries_for_config_entry(registry, self.coordinator.config_entry.entry_id):
            if (item.translation_key or "").startswith("appliance_") and item.unique_id not in known:
                registry.async_remove(item.entity_id)

    @callback
    def _keep(self) -> None:
        """Store the growing energy now and then."""
        if time.time() - self._saved > SAVE_LATER and any(load.since for load in self.learner.appliances):
            self._save()

    @callback
    def _save(self) -> None:
        self._saved = time.time()
        self._store.async_delay_save(self.learner.as_dict, SAVE_SOON)

    async def async_save(self) -> None:
        """Store at once, before the entry is loaded again."""
        await self._store.async_save(self.learner.as_dict())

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
                    "watts": load.watts,
                    "since": load.since,
                    "power": entity(load, "power"),
                    "energy": entity(load, "energy"),
                    "similar": self.learner.similar(load.watts, load.id),
                }
                for load in self.learner.appliances
            ],
            "questions": [
                {"id": load.id, "watts": load.watts, "runs": load.runs, "guess": guess(load, zone)}
                for load in self.learner.questions(zone)
            ],
            "lesson": lesson
            and {
                "name": lesson.name,
                "watts": lesson.watts,
                "expired": lesson.expired(now),
                "similar": self.learner.similar(lesson.watts) if lesson.watts else None,
            },
        }

    @callback
    def act(self, action: str, load_id: str | None, name: str | None) -> bool:
        """Do what the user asked. Return False when it is not possible."""
        learner = self.learner
        new: Load | None = None
        if action == "teach" and name:
            learner.teach(name, time.time())
        elif action == "confirm":
            new = learner.confirm()
            if new is None:
                return False
        elif action == "cancel":
            learner.lesson = None
        else:
            load = learner.find(load_id or "")
            if load is None:
                return False
            known = load in learner.appliances
            if action == "name" and name and not known:
                new = learner.name(load.id, name)
            elif action == "ignore" and not known:
                load.hidden = True
            elif action == "rename" and name and known:
                load.name = name
                self.hass.config_entries.async_schedule_reload(self.coordinator.config_entry.entry_id)
            elif action == "wrong" and known:
                learner.wrong(load, time.time())
            elif action == "forget" and known:
                learner.appliances.remove(load)
                registry = er.async_get(self.hass)
                for kind in ("power", "energy"):
                    unique = unique_id(self.coordinator, load.id, kind)
                    if entity_id := registry.async_get_entity_id("sensor", DOMAIN, unique):
                        registry.async_remove(entity_id)
            else:
                return False
        if new and self.add_sensors:
            self.add_sensors(new)
        self.changed()
        return True


def unique_id(coordinator: SahkotauluCoordinator, load_id: str, kind: str) -> str:
    """Return the unique id of an appliance's sensor."""
    entry = coordinator.config_entry
    return f"{entry.unique_id or entry.entry_id}_appliance_{load_id}_{kind}"


def _entry(hass: HomeAssistant, device_id: str) -> SahkotauluConfigEntry | None:
    device = dr.async_get(hass).async_get(device_id)
    for entry_id in device.config_entries if device else ():
        entry = hass.config_entries.async_get_entry(entry_id)
        if entry and entry.domain == DOMAIN:
            return entry
    return None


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
            ["teach", "confirm", "cancel", "name", "ignore", "rename", "wrong", "forget"]
        ),
        probatio.Optional("load_id"): str,
        probatio.Optional("name"): NAME,
    }
)
@websocket_api.require_admin
@callback
def ws_act(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Change what is known about appliances."""
    entry = _entry(hass, msg["device_id"])
    book = entry.runtime_data.book if entry and entry.state is ConfigEntryState.LOADED else None
    if book is None or not book.act(msg["action"], msg.get("load_id"), msg.get("name")):
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Nothing to change")
        return
    connection.send_result(msg["id"])


@callback
def async_register(hass: HomeAssistant) -> None:
    """Register the commands of the card."""
    websocket_api.async_register_command(hass, ws_subscribe)
    websocket_api.async_register_command(hass, ws_act)
