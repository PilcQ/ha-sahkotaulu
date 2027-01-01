"""What to do with stored data that cannot be read."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

_LOGGER = logging.getLogger(__name__)
# Data of a wrong shape. A file that is not JSON at all is set aside by Home Assistant itself
WRONG_SHAPE = (AttributeError, IndexError, KeyError, TypeError, ValueError)


def _copy(hass: HomeAssistant, key: str) -> Store[Any]:
    return Store(hass, 1, f"{key}.unreadable")


async def async_set_aside(hass: HomeAssistant, key: str, data: Any) -> None:
    """Keep a copy, because the next save writes over the file, and tell about it."""
    await _copy(hass, key).async_save(data)
    _LOGGER.warning(
        "The stored file %s cannot be read, so the meter starts without it. A copy is in .storage/%s.unreadable", key, key
    )


async def async_forget_copy(hass: HomeAssistant, key: str) -> None:
    """Remove the copy, if there is one."""
    await _copy(hass, key).async_remove()
