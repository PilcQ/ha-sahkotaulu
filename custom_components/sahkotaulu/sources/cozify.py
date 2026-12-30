"""Cozify HAN, read straight from its local interface."""

from __future__ import annotations

import asyncio
import json
import logging
import time
from collections.abc import Callable
from typing import Any

from aiohttp import ClientError, ClientSession, ClientTimeout

from ..models import NO_PHASES, Phases, Prices, Reading
from . import SourceError, finite

_LOGGER = logging.getLogger(__name__)

TIMEOUT = 10
SILENCE = 60  # a stream this quiet is taken as broken
STALE = 180  # the reader answers, but the electricity meter has not reported for this long
RETRY_MIN, RETRY_MAX = 5, 300
METER = "HAN_METER_MESSAGE"
FLAG_LATE, FLAG_INCOMPLETE, FLAG_BROKEN = 2, 4, 8


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        return None
    return float(value)


def _three(values: Any, skip: int = 0) -> Phases:
    if not isinstance(values, list) or len(values) < 3 + skip:
        return NO_PHASES
    a, b, c = (_number(v) for v in values[skip : 3 + skip])
    return (a, b, c)


def _net(bought: float | None, sold: float | None) -> float | None:
    if bought is None:
        return None
    return bought - (sold or 0.0)


def parse_meter(data: Any) -> Reading:
    """Turn a meter message into a reading. Index 0 of pi and pe is the total."""
    if not isinstance(data, dict) or not isinstance(data.get("pi"), list) or not data["pi"]:
        raise SourceError("Not a meter message")
    bought, sold = data["pi"], data.get("pe")
    sold_total = _number(sold[0]) if isinstance(sold, list) and sold else None
    p_in, p_out = _three(bought, 1), _three(sold, 1)
    return Reading(
        power=_net(_number(bought[0]), sold_total),
        phase_power=(_net(p_in[0], p_out[0]), _net(p_in[1], p_out[1]), _net(p_in[2], p_out[2])),
        current=_three(data.get("i")),
        voltage=_three(data.get("u")),
        energy_import=_number(data.get("ic")),
        energy_export=_number(data.get("ec")),
        stamp=_number(data.get("ts")),
    )


def parse_history(data: Any) -> list[tuple[float, float]]:
    """10-second samples of bought power. The reader gives kilowatts here, not watts."""
    if not isinstance(data, dict):
        return []
    times, powers, flags = data.get("t"), data.get("i"), data.get("f")
    if not isinstance(times, list) or not isinstance(powers, list) or not isinstance(flags, list):
        return []
    samples = []
    for when, power, flag in zip(times, powers, flags, strict=False):
        kilowatts = _number(power)
        if kilowatts is None or not isinstance(when, int | float) or not isinstance(flag, int):
            continue
        if flag & (FLAG_LATE | FLAG_INCOMPLETE | FLAG_BROKEN):
            continue
        samples.append((float(when), kilowatts * 1000))
    return samples


def parse_reader(data: Any, spot: bool | None = None) -> Prices:
    """Read the price message of a Cozify HAN. It is in cents or another minor unit.

    The reader sends the spot prices also when its user has chosen a fixed price, so the choice has to be known.
    """
    if not isinstance(data, dict) or not isinstance(data.get("currency"), str):
        raise SourceError("Not a price message")
    current = finite(data.get("price"))
    slots = []
    for item in data.get("prices") or []:
        if isinstance(item, list) and len(item) == 2:
            start, price = finite(item[0]), finite(item[1])
            if start is not None and price is not None:
                slots.append((start / 1000, price / 100))
    if spot is False:
        slots = []
    return Prices(data["currency"], None if current is None else current / 100, tuple(sorted(slots)))


def _load_json(raw: str | bytes) -> Any:
    """Parse the reader's answer; runs in a worker thread."""
    return json.loads(raw) if raw.strip() else None


class EventParser:
    """Reads server-sent events line by line."""

    def __init__(self) -> None:
        """Start with no event."""
        self._event = ""
        self._data: list[str] = []

    def feed(self, line: str) -> tuple[str, str] | None:
        """Take one line and return (event, data) when an event is complete."""
        line = line.rstrip("\r\n")
        if not line:
            done = (self._event, "\n".join(self._data)) if self._data else None
            self._event, self._data = "", []
            return done
        name, _, value = line.partition(":")
        value = value.removeprefix(" ")
        if name == "event":
            self._event = value
        elif name == "data":
            self._data.append(value)
        return None


class CozifyHan:
    """Client of one reader. It only reads and never changes the reader's settings."""

    manufacturer = "Cozify"

    def __init__(self, session: ClientSession, host: str) -> None:
        """Remember where the reader is."""
        self._session = session
        self._base = f"http://[{host}]" if ":" in host and "[" not in host and host.count(":") > 1 else f"http://{host}"
        self.name = "Cozify HAN"
        self.model: str | None = "HAN"
        self.sw_version: str | None = None
        self.configuration_url: str | None = f"{self._base}/ui"  # the reader's own pages
        self._last_ts: Any = None
        self._last_change = time.monotonic()

    async def _get(self, path: str) -> Any:
        try:
            async with asyncio.timeout(TIMEOUT):
                async with self._session.get(self._base + path) as response:
                    response.raise_for_status()
                    raw = await response.read()
            return await asyncio.to_thread(_load_json, raw)
        except (ClientError, TimeoutError, ValueError) as err:
            raise SourceError(f"{path}: {type(err).__name__}") from err

    async def async_identify(self) -> str:
        """Return the reader's lasting id and remember its name and version."""
        data = await self._get("/han")
        if not isinstance(data, dict) or not data.get("uuid"):
            raise SourceError("Not a Cozify HAN")
        self.name = str(data.get("name") or self.name)
        self.model = str(data.get("model") or self.model)
        self.sw_version = str(data["version"]) if data.get("version") else None
        return str(data["uuid"])

    async def async_main_fuse(self) -> int | None:
        """Return the main fuse size set in the reader, in amperes."""
        data = await self._get("/configuration")
        fuse = data.get("m", {}).get("f") if isinstance(data, dict) and isinstance(data.get("m"), dict) else None
        return fuse if isinstance(fuse, int) and 0 < fuse <= 1000 else None

    def _accept(self, data: Any) -> Reading:
        reading = parse_meter(data)
        now = time.monotonic()
        if data.get("ts") != self._last_ts:
            self._last_ts, self._last_change = data.get("ts"), now
        elif now - self._last_change > STALE:
            raise SourceError("The electricity meter has stopped reporting")
        return reading

    async def async_read(self) -> Reading:
        """Read the latest values once."""
        return self._accept(await self._get("/meter"))

    async def async_prices(self) -> Any:
        """Return the price message as the reader sends it."""
        return await self._get("/prices")

    async def async_uses_spot(self) -> bool | None:
        """Tell whether the user chose the spot price in the reader. None if the reader does not tell."""
        try:
            data = await self._get("/configuration")
        except SourceError:
            return None
        spot = data.get("s") if isinstance(data, dict) else None
        return spot if isinstance(spot, bool) else None

    async def async_recent_power(self) -> tuple[list[tuple[float, float]], float]:
        """Return the reader's own 10-second history."""
        return parse_history(await self._get("/history/hourly")), 10.0

    async def async_listen(self, on_reading: Callable[[Reading], None]) -> None:
        """Keep the live stream open. Polling covers the breaks."""
        delay = RETRY_MIN
        while True:
            try:
                async for reading in self._stream():
                    delay = RETRY_MIN
                    on_reading(reading)
            except (ClientError, TimeoutError, SourceError, ValueError) as err:
                _LOGGER.debug("Live stream stopped: %s", type(err).__name__)
            await asyncio.sleep(delay)
            delay = min(delay * 2, RETRY_MAX)

    async def _stream(self):
        timeout = ClientTimeout(total=None, connect=TIMEOUT, sock_read=SILENCE)
        async with self._session.get(
            self._base + "/sse", headers={"Accept": "text/event-stream"}, timeout=timeout
        ) as response:
            response.raise_for_status()
            if response.content_type != "text/event-stream":
                raise SourceError("No live stream")
            parser = EventParser()
            async for raw in response.content:
                event = parser.feed(raw.decode("utf-8", "replace"))  # loop-ok: one short SSE line
                if event is None:
                    continue
                data = await asyncio.to_thread(_load_json, event[1])
                if isinstance(data, dict) and METER in (event[0], data.get("type")):
                    yield self._accept(data)
