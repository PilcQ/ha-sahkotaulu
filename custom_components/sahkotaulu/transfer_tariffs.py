"""Transfer prices of Finnish network companies, copied by hand from their own price lists.

The prices are in transfer_prices.json. That file comes with the integration, and price_list.py fetches its newest
version from the main branch of the repository. A change in main is therefore in every home within a day.

Prices are in cents for a kilowatt-hour and euros for a month, with VAT 25.5 % and without the electricity tax.
Every product here has the same hours: the day is 7-22, and a winter day is 7-22 from November to March, Monday to
Saturday. A product with a power fee is apart from the others, because a company may have both.

To update: add a row with its first day after the old ones, and leave the old ones in place. Old receipts show
their fees. Move "checked" of a company only when its own price list was read. Keep "schema" as long as the older
versions of the integration can read the file.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from .const import FINNISH_COMPANIES, TRANSFER_GENERAL, TRANSFERS
from .power_fee import PowerFee, Rule

_LOGGER = logging.getLogger(__name__)
SCHEMA = 1
HIGHEST = 15  # cents for a kilowatt-hour
HIGHEST_FEE = 300  # euros for a month
HIGHEST_FUSE = 250


@dataclass(frozen=True, slots=True)
class Tariff:
    """Prices of one product from its first day until the next tariff. The fees are by the largest main fuse."""

    start: date
    high: float
    low: float
    fees: dict[int, float]
    power: PowerFee | None = None
    tax: float = 0  # electricity tax, c/kWh

    def month(self, fuse: float) -> float | None:
        """Monthly fee for a main fuse, or nothing for a fuse that the product is not for."""
        return next((self.fees[size] for size in sorted(self.fees) if fuse <= size), None)


Products = dict[str, tuple[Tariff, ...]]


@dataclass(frozen=True, slots=True)
class PriceList:
    """Products of a company, each from the oldest tariff to the newest."""

    source: str
    checked: date  # when the prices were last compared with the price list of the company
    products: Products
    power_products: Products = field(default_factory=dict)  # those with a power fee


@dataclass(frozen=True, slots=True)
class PriceFile:
    """What the file tells. The tax is the first day and the price of each rate, oldest first."""

    tax: tuple[tuple[date, float], ...]
    companies: dict[str, PriceList]


def _check(fine: bool) -> None:
    if not fine:
        raise ValueError("Not a possible price")


def _rising(days: list[date]) -> bool:
    return bool(days) and days == sorted(set(days))


def _tariff(kind: str, row: dict[str, Any], power: bool) -> Tariff:
    fees = {int(size): float(fee) for size, fee in row["fees"].items()}
    tariff = Tariff(date.fromisoformat(row["start"]), float(row["high"]), float(row["low"]), fees)
    _check(0 < tariff.high < HIGHEST)
    _check(tariff.low == 0 if kind == TRANSFER_GENERAL else 0 < tariff.low < tariff.high)
    by_size = [fees[size] for size in sorted(fees)]
    _check(bool(fees) and min(fees) > 0 and max(fees) <= HIGHEST_FUSE)
    _check(by_size == sorted(by_size) and all(0 < fee < HIGHEST_FEE for fee in by_size))
    _check(power == ("power" in row))
    if not power:
        return tariff
    terms = row["power"]
    fee = PowerFee(float(terms["price"]), float(terms["threshold"]), Rule(terms["rule"]), float(terms["night"]))
    _check(0 < fee.price < 20 and 0 <= fee.threshold < 100 and 0 < fee.night_weight <= 1)
    return replace(tariff, power=fee)


def _products(given: dict[str, Any], power: bool) -> Products:
    products = {}
    for kind, rows in given.items():
        _check(kind in TRANSFERS)
        products[kind] = tuple(_tariff(kind, row, power) for row in rows)
        _check(_rising([tariff.start for tariff in products[kind]]))
    return products


def _company(name: str, given: dict[str, Any], today: date) -> PriceList:
    checked = date.fromisoformat(given["checked"])
    # A day in the future would win over every later check
    _check(name in FINNISH_COMPANIES and checked <= today + timedelta(days=1) and given["source"].startswith("https://"))
    products = _products(given["products"], False), _products(given.get("power_products", {}), True)
    _check(any(products))
    return PriceList(given["source"], checked, *products)


def parse(raw: bytes | str, today: date) -> PriceFile:
    """Read a price file. A company with an impossible figure is left out, and the others stay."""
    data = json.loads(raw)
    if not isinstance(data, dict) or data.get("schema") != SCHEMA:
        raise ValueError("Not a price file that this version can read")
    companies = {}
    try:
        tax = tuple((date.fromisoformat(row["start"]), float(row["price"])) for row in data["electricity_tax"])
        _check(_rising([start for start, _ in tax]) and all(0 <= price < 10 for _, price in tax))
        given = dict(data["companies"])
    except (AttributeError, KeyError, TypeError, ValueError) as err:
        raise ValueError("Not a price file") from err
    for name, prices in given.items():
        try:
            companies[name] = _company(name, prices, today)
        except AttributeError, KeyError, TypeError, ValueError:
            _LOGGER.warning("The price file has a company whose prices cannot be right. Its earlier prices stay in use")
    return PriceFile(tax, companies)


def merge(old: PriceFile, new: PriceFile) -> PriceFile:
    """Join two files. For each company the one that was checked later stays, and the new one if the days are the same."""
    companies = dict(old.companies)
    for name, prices in new.companies.items():
        if name not in companies or prices.checked >= companies[name].checked:
            companies[name] = prices
    return PriceFile(new.tax if new.tax[-1][0] >= old.tax[-1][0] else old.tax, companies)


# Home Assistant imports the integration outside the event loop, so the file can be read here
BUNDLED = parse((Path(__file__).parent / "transfer_prices.json").read_bytes(), date.max - timedelta(days=1))
_in_use = BUNDLED


def prices_in_use() -> PriceFile:
    """Return the prices that the integration uses now."""
    return _in_use


def use(prices: PriceFile) -> None:
    """Take prices into use in the place of all the earlier ones."""
    global _in_use  # noqa: PLW0603
    _in_use = prices


def tax_at(day: date) -> float:
    """Return the electricity tax of a day, c/kWh. The days before the first known rate have that rate."""
    return next((price for start, price in reversed(_in_use.tax) if start <= day), _in_use.tax[0][1])


def price_list(company: str) -> PriceList | None:
    """Return the price list of a company, if it is known."""
    return _in_use.companies.get(company)


def _known(company: str, kind: str, power: bool) -> tuple[Tariff, ...]:
    """Return the tariffs of a product with their tax. A new tax begins a new tariff."""
    if (prices := price_list(company)) is None:
        return ()
    tariffs = (prices.power_products if power else prices.products).get(kind, ())
    found: list[Tariff] = []
    for n, tariff in enumerate(tariffs):
        ends = tariffs[n + 1].start if n + 1 < len(tariffs) else date.max
        days = [tariff.start, *(start for start, _ in _in_use.tax[1:] if tariff.start < start < ends)]
        found += [replace(tariff, start=day, tax=tax_at(day)) for day in days]
    return tuple(found)


def all_tariffs(company: str, kind: str, fuse: float, power: bool = False) -> list[Tariff]:
    """Return every known tariff that has a fee for the main fuse, oldest first."""
    return [tariff for tariff in _known(company, kind, power) if tariff.month(fuse) is not None]


def find_tariffs(company: str, kind: str, fuse: float, today: date, power: bool = False) -> list[Tariff]:
    """Find the tariff in force today and the known later ones. Empty when the list has none for the main fuse."""
    known = _known(company, kind, power)
    now = [tariff for tariff in known if tariff.start <= today][-1:]
    found = [*now, *(tariff for tariff in known if tariff.start > today)] if now else []
    return found if all(tariff.month(fuse) is not None for tariff in found) else []
