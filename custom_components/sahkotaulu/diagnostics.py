"""Diagnostics without anything that identifies the home."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from homeassistant.core import HomeAssistant

from .const import (
    CONF_COMPANY,
    CONF_FAULT_PHONE,
    CONF_HISTORY,
    CONF_NEXT,
    CONF_ROLE,
    CONF_SELLER,
    CONF_SOURCE,
    CONF_TRANSFER_SEEN,
)
from .coordinator import SahkotauluConfigEntry


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: SahkotauluConfigEntry) -> dict[str, Any]:
    """Return the state of the meter. Address, ids, companies, their numbers and entity names are left out."""
    coordinator = entry.runtime_data
    return {
        "source": entry.data[CONF_SOURCE],
        "role": entry.data[CONF_ROLE],
        "options": {
            key: value
            for key, value in entry.options.items()
            if key not in (CONF_COMPANY, CONF_SELLER, CONF_FAULT_PHONE, CONF_HISTORY, CONF_NEXT, CONF_TRANSFER_SEEN)
        },
        "firmware": coordinator.source.sw_version,
        "available": coordinator.last_update_success,
        "live": coordinator.live,
        "reading": asdict(coordinator.data.reading),
        "free_basis": coordinator.data.free_basis,
        "appliances": [
            {
                "watts": [round(w) for w in load.watts],
                "named": load.name is not None,
                "runs": len(load.runs),
                "parts": [[round(w) for w in part.watts] if part.entity is None else "entity" for part in load.parts],
            }
            for load in (*learner.appliances, *learner.findings)
        ]
        if (learner := coordinator.learner)
        else None,
        "hour_measured_seconds": round(coordinator.hours.measured),
    }
