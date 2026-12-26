"""Fault service numbers of Finnish network companies, copied by hand from their own sites in December 2026.

Only a number that the company itself gives for faults of the electricity network at any hour belongs here. A wrong
number is dangerous, so a company whose number is unclear is left out, and the user types the number.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from .const import CONF_COMPANY, CONF_FAULT_PHONE, CONF_SOURCE, CONF_VOLTAGE_PHASES, SOURCE_COZIFY
from .coordinator import SahkotauluConfigEntry


@dataclass(frozen=True, slots=True)
class FaultService:
    """The number of a company and the page it is on."""

    number: str
    source: str


FAULT_SERVICES: dict[str, FaultService] = {
    "Alva Sähköverkko Oy": FaultService("014 366 4040", "https://www.alva.fi/asiakaspalvelu/vikapaivystys/"),
    "Caruna Espoo Oy": FaultService("0800 195 011", "https://caruna.fi/en/contact-information"),
    "Caruna Oy": FaultService("0800 195 011", "https://caruna.fi/en/contact-information"),
    "Elenia Verkko Oyj": FaultService("0800 100 100", "https://www.elenia.fi/asiointi-ja-palvelut/asiointi/asioi-kanssamme"),
    "Helen Sähköverkko Oy": FaultService(
        "08001 80808", "https://www.helensahkoverkko.fi/ajankohtaista/sahkokatkot/varaudu-sahkokatkoihin"
    ),
    "Imatran Seudun Sähkönsiirto Oy": FaultService(
        "050 344 1241", "https://www.issoy.fi/verkkopalvelu/hairiotilanteet/nollavika/"
    ),
    "Järvi-Suomen Energia Oy": FaultService("0800 90440", "https://www.jseoy.fi/sahkokatkot/tunnistatko-nollavian/"),
    "Kajave Oy": FaultService("0800 9 2500", "https://www.kajave.fi/asiakaspalvelu/vikailmoitukset/"),
    "Keravan Energia Oy": FaultService(
        "020 690 590", "https://www.keravanenergia.fi/en/customer-service/contact-information/"
    ),
    "Kokkolan Energiaverkot Oy": FaultService("06 822 0800", "https://kokkolanenergiaverkot.fi/fi/hairiotilanteet"),
    "KSS Verkko Oy": FaultService(
        "05 885 1800",
        "https://www.kssenergia.fi/a/ajankohtaista/sahkoverkkoyhtion-vikanumero-milloin-sinne-tulisi-soittaa",
    ),
    "Kuopion Sähköverkko Oy": FaultService(
        "0800 180 330", "https://www.kuopionenergia.fi/hairiotilanteet/yhteystiedot-vikatilanteissa/"
    ),
    "Kymenlaakson Sähköverkko Oy": FaultService(
        "05 778 0222", "https://www.ksoy.fi/sahkokatkot/sahkokatkotilanteet-ja-niihin-varautuminen/nollavika/"
    ),
    "Leppäkosken Sähkö Oy": FaultService(
        "03 4503 333", "https://leppakoski.fi/eng/home/customer-service/power-cuts-and-disruptions/"
    ),
    "Nivos Verkot Oy": FaultService("050 386 3900", "https://nivos.fi/asiakaspalvelu/paivystyspalvelu-24-7/"),
    "Nurmijärven Sähköverkko Oy": FaultService(
        "0800 181 811", "https://nurmijarvensahko.fi/en/electricity-distribution/interruptions-in-power-supply/"
    ),
    "Oulun Energia Sähköverkko Oy": FaultService(
        "08 5584 3222", "https://www.oulunenergia.fi/asiointi/yhteystiedot/oulun-energian-yhteystiedot/"
    ),
    "Oulun Seudun Sähkö Verkkopalvelut Oy": FaultService(
        "08 310 1401", "https://www.oulunseudunsahko.fi/sahkoverkko/hairiokartta/"
    ),
    "PKS Sähkönsiirto Oy": FaultService("013 266 3900", "https://pkssahkonsiirto.fi/sahkokatkot/ilmoita-vika/"),
    "Pori Energia Sähköverkot Oy": FaultService(
        "02 633 1161", "https://porienergia.fi/en/power-cuts/power-cut-what-should-i-do/"
    ),
    "Porvoon Sähköverkko Oy": FaultService("020 690 144", "https://pbe.fi/fi/ajankohtaista/vikapalvelut/sahkoverkko/"),
    "Rauman Energia Sähköverkko Oy": FaultService(
        "02 8377 8700", "https://raumanenergia.fi/sahkoverkko/vikapalvelu-ja-tietoa-jakeluhairioista"
    ),
    "Rovakaira Oy": FaultService("016 331 6201", "https://rovakaira.fi/sahkokatkot-ja-vikapalvelut/"),
    "Rovaniemen Verkko Oy": FaultService("016 331 6565", "https://neve.fi/asiakaspalvelu/keskeytykset-ja-hairiot/"),
    "Savon Voima Verkko Oy": FaultService(
        "0800 307 400", "https://savonvoima.fi/kotitalouksille/sahkoverkko/sahkokatkot-ja-hairiot/nollavika/"
    ),
    "Seiverkot Oy": FaultService("06 423 1253", "https://www.seiverkot.fi/hairiot/"),
    "Sipoon Energia Oy": FaultService(
        "020 690 590", "https://www.keravanenergia.fi/en/customer-service/contact-information/"
    ),
    "Tampereen Energia Sähköverkko Oy": FaultService(
        "0800 90171", "https://www.tampereenenergia.fi/asiakastuki/sahko-ja-lampokatkot/"
    ),
    "Turku Energia Sähköverkot Oy": FaultService(
        "0800 02001",
        "https://www.turkuenergia.fi/en/electricity-networks/power-outages/report-a-fault-in-the-electricity-network",
    ),
    "Vaasan Sähköverkko Oy": FaultService("06 324 5700", "https://www.vaasansahkoverkko.fi/sahkokatkot/tee-vikailmoitus/"),
    "Vantaan Energia Sähköverkot Oy": FaultService("0800 0020", "https://www.vantaanenergiasahkoverkot.fi/en/power-cut/"),
}


def has_voltages(entry: SahkotauluConfigEntry) -> bool:
    """Seeing a neutral fault needs the voltage of every phase."""
    return entry.data[CONF_SOURCE] == SOURCE_COZIFY or all(entry.data.get(key) for key in CONF_VOLTAGE_PHASES)


def digits(number: str) -> str:
    """Leave only what is dialled."""
    return re.sub(r"[^0-9+]", "", number)


def fault_number(options: Mapping[str, Any]) -> str:
    """Return the number that the user gave, else that of the chosen company. Empty when neither is known."""
    if (typed := options.get(CONF_FAULT_PHONE)) is not None:
        return typed
    known = FAULT_SERVICES.get(options.get(CONF_COMPANY) or "")
    return known.number if known else ""
