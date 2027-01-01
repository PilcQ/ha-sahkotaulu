"""Mean temperatures of whole days from the nearest station of the Finnish Meteorological Institute (open data)."""

from __future__ import annotations

import asyncio
import logging
import math
import time
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from typing import Any
from xml.etree import ElementTree

import probatio
from aiohttp import ClientError
from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util
from homeassistant.util.location import distance

from .const import DOMAIN
from .sources import SourceError
from .storage import WRONG_SHAPE

_LOGGER = logging.getLogger(__name__)

URL = "https://opendata.fmi.fi/wfs"
QUERY = "fmi::observations::weather::daily::"
FINLAND = "19,59,32,71"
GML = "{http://www.opengis.net/gml/3.2}"
COVERAGE = "{http://www.opengis.net/gmlcov/1.0}"
SIMPLE = "{http://xml.fmi.fi/schema/wfs/2.0}"
TIMEOUT = 30
LONGEST = 370  # days in one request, the service allows 372
RETRY = 1800  # the wait for the mean of yesterday, in seconds
ERROR = 240  # the wait after an error, a little shorter than that of the cards
SILENT = 3  # days without data, after which another station is looked for
FARTHEST = 100  # kilometres. A station farther away does not tell about this home


@dataclass(frozen=True, slots=True)
class Station:
    """A station that measures the temperature."""

    id: str
    name: str
    latitude: float
    longitude: float


def _number(text: str | None) -> float | None:
    try:
        value = float(text or "")
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def parse_stations(raw: bytes) -> list[Station]:
    """Read the stations that have a temperature in the answer. Runs in a worker thread."""
    try:
        root = ElementTree.fromstring(raw)
        points = {}
        for point in root.iter(f"{GML}Point"):
            lat, lon = (point.findtext(f"{GML}pos") or "").split()
            number = point.get(f"{GML}id", "").removeprefix("point-")
            points[lat, lon] = Station(number, point.findtext(f"{GML}name") or number, float(lat), float(lon))
        places = [line.split()[:2] for line in (root.findtext(f".//{COVERAGE}positions") or "").splitlines() if line.strip()]
        values = (root.findtext(f".//{GML}doubleOrNilReasonTupleList") or "").split()
        found = [points[lat, lon] for (lat, lon), value in zip(places, values, strict=True) if _number(value) is not None]
    except (ElementTree.ParseError, ValueError, KeyError) as err:
        raise SourceError("FMI: not a list of stations") from err
    return list(dict.fromkeys(found))


def parse_days(raw: bytes) -> dict[date, float]:
    """Read the mean temperature of each day in Celsius. Runs in a worker thread."""
    try:
        rows = [
            (
                date.fromisoformat((row.findtext(f"{SIMPLE}Time") or "")[:10]),
                _number(row.findtext(f"{SIMPLE}ParameterValue")),
            )
            for row in ElementTree.fromstring(raw).iter(f"{SIMPLE}BsWfsElement")
        ]
    except (ElementTree.ParseError, ValueError) as err:
        raise SourceError("FMI: not a list of days") from err
    return {day: value for day, value in rows if value is not None}


class FmiWeather:
    """Keeps the days of the nearest station, and asks only for those that are missing."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Start without data."""
        self._hass = hass
        self._lock = asyncio.Lock()  # both cards ask at the same time
        self._home: tuple[float, float] | None = None
        self._station: Station | None = None
        self._looked = -math.inf
        self._days: dict[date, float] = {}
        self._since: date | None = None
        self._asked = -math.inf
        self._store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}_fmi")
        self._loaded = False

    async def _load(self) -> None:
        """Bring back the days that were known before a restart."""
        if self._loaded:
            return
        self._loaded = True
        if not (saved := await self._store.async_load()):
            return
        try:
            latitude, longitude = saved["home"]
            station = Station(**saved["station"])
            days = {date.fromisoformat(day): float(value) for day, value in saved["days"].items()}
            since = date.fromisoformat(saved["since"])
        except WRONG_SHAPE:
            _LOGGER.debug("The saved days cannot be read")
            return
        self._home, self._station, self._days, self._since = (latitude, longitude), station, days, since

    async def _save(self) -> None:
        """Keep the days over a restart."""
        if self._home and self._station and self._since:
            days = {str(day): value for day, value in self._days.items()}
            await self._store.async_save(
                {"home": self._home, "station": asdict(self._station), "since": str(self._since), "days": days}
            )

    async def async_forget(self) -> None:
        """Remove the saved days."""
        await self._store.async_remove()

    async def _get(self, query: str, first: date, last: date, **where: str) -> bytes:
        params = {
            "service": "WFS",
            "version": "2.0.0",
            "request": "getFeature",
            "storedquery_id": QUERY + query,
            "parameters": "tday",
            "starttime": f"{first}T00:00:00Z",
            "endtime": f"{last}T00:00:00Z",
            **where,
        }
        try:
            async with asyncio.timeout(TIMEOUT):
                async with async_get_clientsession(self._hass).get(URL, params=params) as response:
                    if response.status != 200:
                        raise SourceError(f"FMI: HTTP {response.status}")
                    return await response.read()
        except (ClientError, TimeoutError) as err:
            raise SourceError(f"FMI: {type(err).__name__}") from None

    def _far(self, station: Station) -> float:
        """Kilometres from home."""
        assert self._home
        return (distance(*self._home, station.latitude, station.longitude) or 0) / 1000

    async def _find(self, today: date) -> None:
        """Find the nearest station. The stations of all Finland are asked for, so the place of the home is not sent."""
        # The mean of yesterday may not be out yet
        raw = await self._get("multipointcoverage", today - timedelta(days=2), today - timedelta(days=2), bbox=FINLAND)
        stations = await asyncio.to_thread(parse_stations, raw)
        if not stations:
            raise SourceError("FMI: no stations")
        nearest = min(stations, key=self._far)
        self._looked = time.monotonic()
        if nearest != self._station:
            self._station, self._days, self._since = nearest, {}, None

    async def _fill(self, first: date, yesterday: date) -> None:
        """Ask for the days that are not known."""
        assert self._station
        spans = []
        if self._since is None:
            spans.append((first, yesterday))
        else:
            if first < self._since:
                spans.append((first, self._since - timedelta(days=1)))
            newest = max(self._days, default=self._since)
            if newest < yesterday:
                spans.append((newest, yesterday))
        found: dict[date, float] = {}
        for start, end in spans:
            while start <= end:
                last = min(end, start + timedelta(days=LONGEST - 1))
                raw = await self._get("simple", start, last, fmisid=self._station.id)
                found |= await asyncio.to_thread(parse_days, raw)
                start = last + timedelta(days=1)
        self._days |= found
        self._since = min(first, self._since or first)

    async def async_days(self, count: int) -> dict[str, Any]:
        """Return the station and its latest whole days as (start in milliseconds, Celsius)."""
        async with self._lock:
            await self._load()
            today = dt_util.now().date()
            first, yesterday = today - timedelta(days=count), today - timedelta(days=1)
            home = (self._hass.config.latitude, self._hass.config.longitude)
            if home != self._home:
                self._home, self._station, self._looked, self._asked = home, None, -math.inf, -math.inf
            now = time.monotonic()
            silent = max(self._days, default=yesterday) < today - timedelta(days=SILENT) and now - self._looked >= 86400
            near = self._station is not None and self._far(self._station) <= FARTHEST
            # A longer time is asked for at once, the others wait
            longer = near and self._since is not None and first < self._since
            missing = near and (self._since is None or longer or yesterday not in self._days)
            due = longer or now - self._asked >= (RETRY if self._days else ERROR)
            if due and (self._station is None or silent or missing):
                self._asked = now
                try:
                    if self._station is None or silent:
                        await self._find(today)
                    if self._far(self._station) <= FARTHEST:
                        await self._fill(first, yesterday)
                        await self._save()
                except SourceError as err:
                    if not self._days:
                        raise
                    _LOGGER.debug("Known days are used: %s", err)
            if self._station is None or (self._far(self._station) <= FARTHEST and not self._days):
                raise SourceError("FMI: no data")
            far = self._far(self._station)
            return {
                "station": self._station.name,
                "distance": round(far, 1),
                "near": far <= FARTHEST,
                "days": [
                    (round(dt_util.start_of_local_day(day).timestamp() * 1000), value)
                    for day, value in sorted(self._days.items())
                    if first <= day <= yesterday
                ],
            }


@websocket_api.websocket_command(
    {
        probatio.Required("type"): "sahkotaulu/fmi",
        probatio.Optional("days", default=365): probatio.All(int, probatio.Range(min=1, max=731)),
    }
)
@websocket_api.async_response
async def ws_fmi(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Send the days of the nearest station."""
    weather: FmiWeather = hass.data.setdefault(f"{DOMAIN}_fmi", FmiWeather(hass))
    try:
        result = await weather.async_days(msg["days"])
    except SourceError as err:
        _LOGGER.debug("%s", err)
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, str(err))
        return
    connection.send_result(msg["id"], result)


async def async_forget(hass: HomeAssistant) -> None:
    """Remove the saved days when the last meter is removed."""
    if not hass.config_entries.async_entries(DOMAIN):
        await hass.data.pop(f"{DOMAIN}_fmi", FmiWeather(hass)).async_forget()


@callback
def async_register(hass: HomeAssistant) -> None:
    """Register the command of the cards."""
    websocket_api.async_register_command(hass, ws_fmi)
