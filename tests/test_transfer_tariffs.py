"""The price lists of the network companies."""

from datetime import date

import pytest

from custom_components.sahkotaulu.const import FINNISH_COMPANIES, TRANSFER_GENERAL, TRANSFERS
from custom_components.sahkotaulu.transfer_tariffs import BUNDLED, all_tariffs, find_tariffs

POWER_PRODUCTS = [(name, kind) for name, prices in BUNDLED.companies.items() for kind in prices.power_products]
PRODUCTS = [(name, kind) for name, prices in BUNDLED.companies.items() for kind in prices.products]


@pytest.mark.parametrize(("company", "kind"), PRODUCTS)
def test_products(company, kind):
    """A slip of the hand in the lists is caught."""
    tariffs = BUNDLED.companies[company].products[kind]
    assert company in FINNISH_COMPANIES and kind in TRANSFERS
    assert [t.start for t in tariffs] == sorted({t.start for t in tariffs})
    for tariff in tariffs:
        assert 0 < tariff.high < 15 and (tariff.low == 0 if kind == TRANSFER_GENERAL else 0 < tariff.low < tariff.high)
        fees = [tariff.fees[size] for size in sorted(tariff.fees)]
        assert fees == sorted(fees) and 0 < fees[0] and fees[-1] < 300
        assert max(tariff.fees) == 63 and tariff.month(64) is None


@pytest.mark.parametrize(("company", "kind"), POWER_PRODUCTS)
def test_products_with_a_power_fee(company, kind):
    assert company in FINNISH_COMPANIES and BUNDLED.companies[company].source.startswith("https://")
    for tariff in BUNDLED.companies[company].power_products[kind]:
        assert 0 < tariff.high < 15 and (tariff.low == 0 if kind == TRANSFER_GENERAL else 0 < tariff.low < tariff.high)
        assert tariff.power and 0.5 < tariff.power.price < 10 and 0 < tariff.power.night_weight <= 1


def test_power_fee_is_asked_for_apart():
    today, name = date(2027, 1, 1), "Helen Sähköverkko Oy"
    helen = find_tariffs(name, "night", 80, today, power=True)[0]
    assert (helen.power.price, helen.power.rule, helen.power.night_weight) == (1.97, "top_3_monthly", 0.8)
    assert find_tariffs(name, "night", 100, today, power=True) == []
    assert find_tariffs(name, "general", 25, today)[0].power is None
    lahti = "Lahti Energia Sähköverkko Oy"
    assert [all_tariffs(lahti, "general", 25, power)[0].high for power in (False, True)] == [3.95, 3.11]


def test_find_tariffs():
    name = "Oulun Energia Sähköverkko Oy"
    assert [t.high for t in find_tariffs(name, "night", 25, date(2026, 12, 31))] == [2.69, 2.80]
    assert [t.high for t in find_tariffs(name, "night", 25, date(2027, 1, 1))] == [2.80]
    assert find_tariffs(name, "night", 25, date(2025, 12, 31)) == []
    assert find_tariffs(name, "night", 80, date(2027, 1, 1)) == []
    assert find_tariffs("Helen Sähköverkko Oy", "night", 25, date(2027, 1, 1)) == []
    assert find_tariffs("Muu Oy", "night", 25, date(2027, 1, 1)) == []
    caruna = find_tariffs("Caruna Oy", "general", 25, date(2027, 1, 1))[0]
    assert [caruna.month(fuse) for fuse in (16, 20, 25, 63)] == [22.25, 29.71, 29.71, 138.75]
