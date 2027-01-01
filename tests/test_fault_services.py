"""The fault service numbers of the network companies."""

import re

import pytest

from custom_components.sahkotaulu.const import FINNISH_COMPANIES
from custom_components.sahkotaulu.fault_services import FAULT_SERVICES, digits, fault_number
from custom_components.sahkotaulu.transfer_tariffs import BUNDLED


@pytest.mark.parametrize("company", FAULT_SERVICES)
def test_numbers(company):
    """A slip of the hand in the list is caught."""
    service = FAULT_SERVICES[company]
    assert company in FINNISH_COMPANIES
    assert re.fullmatch(r"0[\d ]+\d", service.number) and 8 <= len(digits(service.number)) <= 10
    assert service.source.startswith("https://")


# Lahti gives two numbers at any hour and does not tell which is for a neutral fault, so the user types it
UNCLEAR = {"Lahti Energia Sähköverkko Oy"}


def test_every_company_with_prices_has_a_number():
    assert set(BUNDLED.companies) - set(FAULT_SERVICES) == UNCLEAR


def test_no_default():
    assert fault_number({}) == fault_number({"transfer_company": "Muu Oy"}) == ""
    # The user can also want no number at all
    assert fault_number({"transfer_company": "Caruna Oy", "fault_phone": ""}) == ""
