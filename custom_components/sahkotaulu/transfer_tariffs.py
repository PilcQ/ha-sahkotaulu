"""Transfer prices of Finnish network companies, copied by hand from their own price lists.

Prices are in cents for a kilowatt-hour and euros for a month, with VAT 25.5 % and without the electricity tax.
Every product here has the same hours: the day is 7-22, and a winter day is 7-22 from November to March, Monday to
Saturday. A product with a power fee is apart from the others, because a company may have both.

To update: add a Tariff with its first day after the old ones, and leave the old ones in place. Old receipts show
their fees.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from .const import TRANSFER_GENERAL, TRANSFER_NIGHT, TRANSFER_SEASON
from .power_fee import PowerFee, Rule


@dataclass(frozen=True, slots=True)
class Tariff:
    """Prices of one product from its first day until the next tariff. The fees are by the largest main fuse."""

    start: date
    high: float
    low: float
    fees: dict[int, float]
    power: PowerFee | None = None

    def month(self, fuse: float) -> float | None:
        """Monthly fee for a main fuse, or nothing for a fuse that the product is not for."""
        return next((self.fees[size] for size in sorted(self.fees) if fuse <= size), None)


@dataclass(frozen=True, slots=True)
class PriceList:
    """Products of a company, each from the oldest tariff to the newest."""

    source: str
    products: dict[str, tuple[Tariff, ...]]
    power_products: dict[str, tuple[Tariff, ...]] = field(default_factory=dict)  # those with a power fee


def _fees(*fees: float) -> dict[int, float]:
    return dict(zip((25, 35, 50, 63), fees, strict=True))


_CARUNA_NIGHT = {16: 29.88} | _fees(38.03, 69.94, 115.10, 179.58)
_ELENIA_GENERAL = _fees(22.79, 39.34, 73.79, 98.58)
_ELENIA_NIGHT = _fees(39.58, 66.11, 106.36, 156.61)
_ELENIA_SEASON = _fees(47.10, 85.93, 126.98, 174.76)
_JSE_TIMED = _fees(81.21, 140.66, 205.93, 268.29)
_KSOY_TIMED = _fees(47.60, 77.23, 107.67, 133.97)
_LEPPAKOSKI_TIMED = _fees(37.65, 62.35, 91.80, 115.89)
_PKS_TIMED = _fees(61.84, 90.42, 134.39, 175.81)
_PORI_TIMED = _fees(27.15, 38.67, 57.60, 74.69)
_TURKU_TIMED = _fees(20.57, 30.03, 44.21, 56.51)
_VAASA_TIMED = {25: 31.91, 35: 50.54, 63: 83.36}
_ALVA_2026 = _fees(12.11, 21.59, 38.63, 51.03)
_ALVA_2027 = _fees(12.95, 23.10, 41.33, 54.59)
_ESPOO_2027 = _fees(16.64, 17.76, 18.88, 20.00)
# Without a threshold also for small main fuses. From 2029 on the fee has to follow the national model
_HELEN_POWER = PowerFee(1.97, 0, Rule.TOP_3, night_weight=0.8)
_KUOPIO_POWER = PowerFee(1.32, 0, Rule.TOP_1)
_LAHTI_POWER = PowerFee(1.13, 0, Rule.ROLLING_12)

PRICE_LISTS: dict[str, PriceList] = {
    "Alva Sähköverkko Oy": PriceList(
        "https://www.alva.fi/sahkoverkko/tuotteet-palvelut-hinnastot/hinnastot-ja-sopimusehdot/verkkopalveluhinnastot/",
        {
            TRANSFER_GENERAL: (
                Tariff(date(2026, 4, 1), 2.26, 0, _ALVA_2026),
                Tariff(date(2027, 1, 1), 2.41, 0, _ALVA_2027),
            ),
            TRANSFER_SEASON: (
                Tariff(date(2026, 4, 1), 3.16, 1.92, _ALVA_2026),
                Tariff(date(2027, 1, 1), 3.36, 2.03, _ALVA_2027),
            ),
        },
    ),
    "Caruna Espoo Oy": PriceList(
        "https://caruna.fi/hinnasto",
        {
            TRANSFER_GENERAL: (
                Tariff(date(2026, 1, 1), 2.77, 0, {63: 8.18}),
                Tariff(date(2027, 1, 1), 2.77, 0, _fees(8.75, 9.65, 10.63, 11.62)),
            ),
            TRANSFER_NIGHT: (
                Tariff(date(2026, 1, 1), 2.64, 1.15, {63: 16.00}),
                Tariff(date(2027, 1, 1), 2.64, 1.15, _ESPOO_2027),
            ),
            TRANSFER_SEASON: (
                Tariff(date(2026, 1, 1), 3.77, 1.34, {63: 16.00}),
                Tariff(date(2027, 1, 1), 3.77, 1.34, _ESPOO_2027),
            ),
        },
    ),
    "Caruna Oy": PriceList(
        "https://caruna.fi/hinnasto",
        {
            TRANSFER_GENERAL: (Tariff(date(2024, 9, 1), 5.26, 0, {16: 22.25} | _fees(29.71, 51.68, 88.54, 138.75)),),
            TRANSFER_NIGHT: (Tariff(date(2024, 9, 1), 5.11, 3.12, _CARUNA_NIGHT),),
            TRANSFER_SEASON: (Tariff(date(2024, 9, 1), 6.73, 3.23, _CARUNA_NIGHT),),
        },
    ),
    # Lowered for January-April 2027. The same list gives the normal prices, which are expected back in May.
    "Elenia Verkko Oyj": PriceList(
        "https://www.elenia.fi/asiointi-ja-palvelut/hinnastot/verkkopalvelutuotteet-ja-maksut",
        {
            TRANSFER_GENERAL: (
                Tariff(date(2026, 12, 1), 5.89, 0, _ELENIA_GENERAL),
                Tariff(date(2027, 1, 1), 0.29, 0, _fees(1.13, 1.96, 3.69, 4.92)),
                Tariff(date(2027, 5, 1), 5.89, 0, _ELENIA_GENERAL),
            ),
            TRANSFER_NIGHT: (
                Tariff(date(2026, 12, 1), 4.53, 2.76, _ELENIA_NIGHT),
                Tariff(date(2027, 1, 1), 0.23, 0.14, _fees(1.97, 3.30, 5.31, 7.82)),
                Tariff(date(2027, 5, 1), 4.53, 2.76, _ELENIA_NIGHT),
            ),
            TRANSFER_SEASON: (
                Tariff(date(2026, 12, 1), 5.56, 2.76, _ELENIA_SEASON),
                Tariff(date(2027, 1, 1), 0.28, 0.14, _fees(2.35, 4.29, 6.34, 8.73)),
                Tariff(date(2027, 5, 1), 5.56, 2.76, _ELENIA_SEASON),
            ),
        },
    ),
    "Helen Sähköverkko Oy": PriceList(
        "https://www.helensahkoverkko.fi/henkiloasiakkaat/tietoa-sahkonkulutuksesta/Verkkopalvelutuotteet-ja-hinnat",
        {TRANSFER_GENERAL: (Tariff(date(2026, 10, 1), 4.72, 0, {63: 6.53}),)},
        {TRANSFER_NIGHT: (Tariff(date(2026, 10, 1), 2.96, 1.56, {80: 20.46}, _HELEN_POWER),)},
    ),
    "Järvi-Suomen Energia Oy": PriceList(
        "https://www.jseoy.fi/palvelut-ja-hinnat/verkkopalvelumaksut/",
        {
            TRANSFER_GENERAL: (Tariff(date(2026, 7, 1), 5.49, 0, _fees(47.55, 84.54, 131.23, 166.77)),),
            TRANSFER_NIGHT: (Tariff(date(2026, 7, 1), 4.68, 3.06, _JSE_TIMED),),
            TRANSFER_SEASON: (Tariff(date(2026, 7, 1), 6.06, 3.58, _JSE_TIMED),),
        },
    ),
    "Kuopion Sähköverkko Oy": PriceList(
        "https://www.kuopionenergia.fi/wp-content/uploads/2026/10/ke_sahkon_verkkopalveluhinnasto_a4_2026_261022.pdf",
        {TRANSFER_GENERAL: (Tariff(date(2026, 7, 1), 3.21, 0, {63: 6.78}),)},
        {TRANSFER_NIGHT: (Tariff(date(2026, 7, 1), 2.27, 1.36, {63: 12.32}, _KUOPIO_POWER),)},
    ),
    "Kymenlaakson Sähköverkko Oy": PriceList(
        "https://www.ksoy.fi/wp-content/uploads/2026/07/Pienasiakkaat-hinnasto-2026.pdf",
        {
            TRANSFER_GENERAL: (Tariff(date(2026, 4, 1), 2.845, 0, _fees(23.87, 49.05, 66.83, 98.32)),),
            TRANSFER_NIGHT: (Tariff(date(2026, 4, 1), 2.821, 0.968, _KSOY_TIMED),),
            TRANSFER_SEASON: (Tariff(date(2026, 4, 1), 3.919, 1.263, _KSOY_TIMED),),
        },
    ),
    # The products without a power fee are those of houses. A flat has a lower monthly fee
    "Lahti Energia Sähköverkko Oy": PriceList(
        "https://www.lahtienergia.fi/en/lahti-energia-sahkoverkko-en/electricity-network-prices/electricity-distribution-fees",
        {
            TRANSFER_GENERAL: (Tariff(date(2027, 1, 1), 3.95, 0, _fees(20.08, 25.23, 33.01, 39.78)),),
            TRANSFER_NIGHT: (Tariff(date(2027, 1, 1), 4.66, 2.00, _fees(25.73, 30.87, 38.78, 45.56)),),
        },
        {
            TRANSFER_GENERAL: (Tariff(date(2027, 1, 1), 3.11, 0, {63: 7.97}, _LAHTI_POWER),),
            TRANSFER_NIGHT: (Tariff(date(2027, 1, 1), 3.60, 1.48, {63: 14.43}, _LAHTI_POWER),),
        },
    ),
    "Leppäkosken Sähkö Oy": PriceList(
        "https://leppakoski.fi/wp-content/uploads/2026/09/Verkkopalveluhinnasto-1.11.2026.pdf",
        {
            TRANSFER_GENERAL: (Tariff(date(2026, 11, 1), 4.86, 0, _fees(21.56, 30.16, 54.65, 69.94)),),
            TRANSFER_NIGHT: (Tariff(date(2026, 11, 1), 5.16, 3.04, _LEPPAKOSKI_TIMED),),
            TRANSFER_SEASON: (Tariff(date(2026, 11, 1), 5.67, 3.24, _LEPPAKOSKI_TIMED),),
        },
    ),
    # The fees of 2026 are given for a year
    "Oulun Energia Sähköverkko Oy": PriceList(
        "https://www.oulunenergia.fi/sahkoverkko/hinnastot-oulu/verkkopalveluhinnasto/",
        {
            TRANSFER_GENERAL: (
                Tariff(date(2026, 1, 1), 3.18, 0, {63: 6.99}),
                Tariff(date(2027, 1, 1), 3.31, 0, {63: 7.83}),
            ),
            TRANSFER_NIGHT: (
                Tariff(date(2026, 1, 1), 2.69, 1.63, {25: 20.33, 35: 25.99, 63: 41.15}),
                Tariff(date(2027, 1, 1), 2.80, 1.71, {25: 22.77, 35: 29.12, 63: 46.08}),
            ),
            TRANSFER_SEASON: (
                Tariff(date(2026, 1, 1), 2.91, 1.95, {25: 25.99, 35: 35.48, 63: 61.03}),
                Tariff(date(2027, 1, 1), 3.04, 2.03, {25: 29.12, 35: 39.73, 63: 68.36}),
            ),
        },
    ),
    # The list shows the prices with the electricity tax too. These are without it.
    "PKS Sähkönsiirto Oy": PriceList(
        "https://pkssahkonsiirto.fi/wp-content/uploads/pkss_verkkopalveluhinnasto_01082026.pdf",
        {
            TRANSFER_GENERAL: (Tariff(date(2026, 8, 1), 5.463, 0, _fees(42.00, 65.62, 102.43, 139.37)),),
            TRANSFER_NIGHT: (Tariff(date(2026, 8, 1), 5.837, 2.279, _PKS_TIMED),),
            TRANSFER_SEASON: (Tariff(date(2026, 8, 1), 7.491, 2.323, _PKS_TIMED),),
        },
    ),
    "Pori Energia Sähköverkot Oy": PriceList(
        "https://porienergia.fi/sahkonsiirto/tietoa-sahkonsiirrosta/siirtohinnastot-ja-sopimusehdot/"
        "sahkon-verkkopalveluhinnasto/",
        {
            TRANSFER_GENERAL: (Tariff(date(2026, 10, 1), 3.87, 0, _fees(15.55, 21.76, 31.85, 40.46)),),
            TRANSFER_NIGHT: (Tariff(date(2026, 10, 1), 3.87, 1.97, _PORI_TIMED),),
            TRANSFER_SEASON: (Tariff(date(2026, 10, 1), 7.34, 2.21, _PORI_TIMED),),
        },
    ),
    "Savon Voima Verkko Oy": PriceList(
        "https://savonvoima.fi/hinnastot-ja-sopimusehdot/verkkopalveluhinnasto/",
        {
            TRANSFER_GENERAL: (Tariff(date(2026, 6, 1), 5.20, 0, _fees(36.80, 56.20, 80.90, 104.60)),),
            TRANSFER_SEASON: (Tariff(date(2026, 6, 1), 9.10, 3.10, _fees(39.60, 65.20, 110.90, 150.90)),),
        },
    ),
    "Tampereen Energia Sähköverkko Oy": PriceList(
        "https://www.tampereenenergia.fi/sahko/verkkopalvelutuotteet/verkkopalveluhinnasto/",
        {
            TRANSFER_GENERAL: (Tariff(date(2026, 1, 1), 3.26, 0, _fees(6.02, 7.78, 17.01, 31.40)),),
            TRANSFER_NIGHT: (Tariff(date(2026, 1, 1), 3.48, 1.41, _fees(14.61, 20.46, 35.94, 56.26)),),
            TRANSFER_SEASON: (Tariff(date(2026, 1, 1), 5.57, 2.41, {25: 26.30, 35: 48.48, 63: 82.32}),),
        },
    ),
    "Turku Energia Sähköverkot Oy": PriceList(
        "https://www.turkuenergia.fi/sahkoverkot/hinnastot/verkkopalveluhinnasto",
        {
            TRANSFER_GENERAL: (Tariff(date(2024, 9, 1), 1.91, 0, _fees(7.63, 14.31, 25.53, 35.29)),),
            TRANSFER_NIGHT: (Tariff(date(2024, 9, 1), 1.87, 0.89, _TURKU_TIMED),),
            TRANSFER_SEASON: (Tariff(date(2024, 9, 1), 4.25, 1.71, _TURKU_TIMED),),
        },
    ),
    "Vaasan Sähköverkko Oy": PriceList(
        "https://www.vaasansahkoverkko.fi/sahkonsiirto/siirtohinnat/",
        {
            TRANSFER_GENERAL: (Tariff(date(2026, 4, 1), 4.83, 0, {25: 11.51, 35: 16.11, 63: 26.47}),),
            TRANSFER_NIGHT: (Tariff(date(2026, 4, 1), 4.32, 1.46, _VAASA_TIMED),),
            TRANSFER_SEASON: (Tariff(date(2026, 4, 1), 6.06, 1.63, _VAASA_TIMED),),
        },
    ),
    "Vantaan Energia Sähköverkot Oy": PriceList(
        "https://www.vantaanenergiasahkoverkot.fi/tuotteet-ja-palvelut/verkkopalvelut/",
        {
            TRANSFER_GENERAL: (Tariff(date(2026, 4, 1), 3.30, 0, {63: 6.00}),),
            TRANSFER_NIGHT: (Tariff(date(2026, 4, 1), 3.80, 1.61, {63: 12.00}),),
            TRANSFER_SEASON: (Tariff(date(2026, 4, 1), 4.30, 2.70, {63: 12.00}),),
        },
    ),
}


def _known(company: str, kind: str, power: bool) -> tuple[Tariff, ...]:
    if (prices := PRICE_LISTS.get(company)) is None:
        return ()
    return (prices.power_products if power else prices.products).get(kind, ())


def all_tariffs(company: str, kind: str, fuse: float, power: bool = False) -> list[Tariff]:
    """Return every known tariff that has a fee for the main fuse, oldest first."""
    return [tariff for tariff in _known(company, kind, power) if tariff.month(fuse) is not None]


def find_tariffs(company: str, kind: str, fuse: float, today: date, power: bool = False) -> list[Tariff]:
    """Find the tariff in force today and the known later ones. Empty when the list has none for the main fuse."""
    known = _known(company, kind, power)
    now = [tariff for tariff in known if tariff.start <= today][-1:]
    found = [*now, *(tariff for tariff in known if tariff.start > today)] if now else []
    return found if all(tariff.month(fuse) is not None for tariff in found) else []
