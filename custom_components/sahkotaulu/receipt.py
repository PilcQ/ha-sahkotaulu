"""Sums the energy and the cost of a longer time for the receipt card.

The card would need every hour of every appliance for this. A year of them is too much for a phone.
"""

from __future__ import annotations

from bisect import bisect_right
from collections.abc import Callable, Iterable, Sequence
from datetime import datetime, timedelta
from itertools import pairwise
from typing import Any

import probatio
from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .contracts import for_receipt, tax_at
from .fee_receipt import for_card, other_price, whole_months

# Rows of so many days are in memory at a time
CHUNK = timedelta(days=31)
# How far back earlier use is looked for
BEFORE = timedelta(days=400)
UNITS = {"energy": "kWh", "power": "W"}
TYPES = {"change", "mean"}

Rows = dict[str, list[dict[str, Any]]]
Read = Callable[[datetime, datetime, set[str], str], Rows]


class Sum:
    """Energy, its cost, and how much of the energy had a price."""

    def __init__(self) -> None:
        """Start from nothing."""
        self.kwh = self.cost = self.priced = self.move = self.moved = self.tax = 0.0

    def add(self, kwh: float, price: float | None, move: float | None, tax: float = 0.0) -> None:
        """Add the energy of an hour with the prices of that hour."""
        self.kwh += kwh
        if price is None:
            return
        self.cost += kwh * price
        self.priced += kwh
        if move is not None:
            self.move += kwh * move
            self.moved += kwh
            self.tax += kwh * tax

    def as_dict(self) -> dict[str, float]:
        """Return the sums for the card."""
        return {key: round(value, 5) for key, value in vars(self).items()}


def _energy(row: dict[str, Any], hours: float) -> float:
    """Return the energy of a row in kWh, from an energy or a power sensor."""
    if (change := row.get("change")) is not None:
        return max(0.0, change)
    return max(0.0, row.get("mean") or 0.0) * hours / 1000


def summarize(
    read: Read,
    edges: list[datetime],
    now: datetime,
    main: str,
    price: str | None,
    transfer: str | None,
    others: Iterable[str],
    taxes: Sequence[tuple[float, float]] = (),
    other_price: Callable[[float], float] | None = None,
) -> dict[str, Any]:
    """Sum the time between the edges: the bought energy of each step, and each appliance over the whole time.

    The electricity tax is given from each start on, oldest first. With the prices of another transfer product
    the energy is priced by it too.
    """
    tax_starts = [at for at, _ in taxes]
    start, end = edges[0], min(edges[-1], now)
    marks = [edge.timestamp() for edge in edges]
    steps: list[Sum | None] = [None] * (len(edges) - 1)
    items = {entity_id: Sum() for entity_id in others}
    ids = {main, *items, *filter(None, (price, transfer))}
    first: float | None = None
    other = 0.0

    def add(rows: Rows, hours: float) -> float | None:
        nonlocal first, other
        prices, moves = ({row["start"]: row.get("mean") for row in rows.get(key or "", [])} for key in (price, transfer))
        for row in rows.get(main, []):
            at = row["start"]
            first = at if first is None else min(first, at)
            step = bisect_right(marks, at) - 1
            if not 0 <= step < len(steps):
                continue
            total = steps[step] = steps[step] or Sum()
            known = bisect_right(tax_starts, at) - 1
            total.add(_energy(row, hours), prices.get(at), moves.get(at), taxes[known][1] if known >= 0 else 0.0)
            if other_price and prices.get(at) is not None and moves.get(at) is not None:
                other += _energy(row, hours) * other_price(at)
        for entity_id, total in items.items():
            for row in rows.get(entity_id, []):
                total.add(_energy(row, hours), prices.get(row["start"]), moves.get(row["start"]))
        return max((row["end"] for row in rows.get(main, [])), default=None)

    done: float | None = None
    at = start
    while at < end:
        until = min(at + CHUNK, end)
        done = add(read(at, until, ids, "hour"), 1) or done
        at = until
    if edges[-1] > now:
        # The hour that is still going on is only in the short statistics
        since = max(start, now - timedelta(hours=2), dt_util.utc_from_timestamp(done or 0))
        if since < end:
            add(read(since, end, ids, "5minute"), 1 / 12)

    earlier = any(read(start - CHUNK, start, {main}, "hour").values()) or any(
        read(start - BEFORE, start - CHUNK, {main}, "month").values()
    )
    return {
        "steps": [total and total.as_dict() for total in steps],
        "items": {entity_id: total.as_dict() for entity_id, total in items.items()},
        "first": None if first is None else round(first * 1000),
        "earlier": earlier,
        **({"other": other} if other_price else {}),
    }


@websocket_api.websocket_command(
    {
        probatio.Required("type"): "sahkotaulu/receipt",
        # The card knows the days of the user's time zone. In milliseconds
        probatio.Required("edges"): probatio.All(
            [probatio.All(int, probatio.Range(min=0, max=4102444800000))], probatio.Length(min=2, max=32)
        ),
        probatio.Required("main"): cv.entity_id,
        probatio.Optional("price"): cv.entity_id,
        probatio.Optional("transfer"): cv.entity_id,
        probatio.Optional("others", default=list): probatio.All([cv.entity_id], probatio.Length(max=100)),
    }
)
@websocket_api.async_response
async def ws_receipt(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Send the sums of a day, a week, a month or a year."""
    edges = [dt_util.utc_from_timestamp(edge / 1000) for edge in msg["edges"]]
    if any(a >= b for a, b in pairwise(edges)) or edges[-1] - edges[0] > timedelta(days=367):
        connection.send_error(msg["id"], websocket_api.ERR_INVALID_FORMAT, "The edges must grow and cover a year at most")
        return
    if "recorder" not in hass.config.components:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "The recorder is not in use")
        return
    from homeassistant.components.recorder import get_instance  # noqa: PLC0415
    from homeassistant.components.recorder.statistics import statistics_during_period  # noqa: PLC0415

    # The meter of the card knows the contracts
    entity = er.async_get(hass).async_get(msg["main"])
    entry = hass.config_entries.async_get_entry(entity.config_entry_id) if entity and entity.config_entry_id else None
    options = entry.options if entry and entry.domain == DOMAIN else {}

    months = whole_months(edges[0].timestamp(), edges[-1].timestamp(), dt_util.utcnow().timestamp())
    peaks = entry.runtime_data.peaks if entry and options and entry.state is ConfigEntryState.LOADED else None

    def read(start: datetime, end: datetime, ids: set[str], period: str) -> Rows:
        return statistics_during_period(hass, start, end, ids, period, UNITS, TYPES)

    result = await get_instance(hass).async_add_executor_job(
        summarize,
        read,
        edges,
        dt_util.utcnow(),
        msg["main"],
        msg.get("price"),
        msg.get("transfer"),
        msg["others"],
        tax_at(options),
        other_price(options, months[0] if len(months) == 1 else None),
    )
    other, moved = result.pop("other", None), sum(step["move"] for step in result["steps"] if step)
    if power := for_card(options, peaks.hours if peaks else (), months, moved, other):
        result["power"] = power
    connection.send_result(msg["id"], {**result, **for_receipt(options, edges[0].timestamp(), edges[-1].timestamp())})


@callback
def async_register(hass: HomeAssistant) -> None:
    """Register the command of the card."""
    websocket_api.async_register_command(hass, ws_receipt)
