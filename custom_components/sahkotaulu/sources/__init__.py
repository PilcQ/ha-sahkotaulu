"""Where readings come from. A new meter brand is one new file here."""

from __future__ import annotations

from collections.abc import Callable
from typing import Protocol

from ..models import Reading


class SourceError(Exception):
    """The meter cannot be read."""


class Source(Protocol):
    """What the coordinator needs from a meter."""

    name: str
    model: str | None
    manufacturer: str | None
    sw_version: str | None
    configuration_url: str | None

    async def async_read(self) -> Reading:
        """Read the meter once."""

    async def async_listen(self, on_reading: Callable[[Reading], None]) -> None:
        """Report readings as they arrive, until cancelled."""

    async def async_recent_power(self) -> tuple[list[tuple[float, float]], float]:
        """Bought power of the last moments: (Unix time, watts) and the step in seconds."""
