"""Shared test helpers. No test touches a real reader."""

import asyncio
import functools
import importlib
import json
from pathlib import Path

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

HOST = "192.0.2.10"
UUID = "7f2f8c1e-2c6d-4a25-b2b1-6f6a27d5f5de"
METER = json.loads((Path(__file__).parent / "fixtures" / "meter.json").read_text())


def _only_outside_event_loop(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            return func(*args, **kwargs)
        raise AssertionError("The reader's answer was parsed in the event loop")

    return wrapper


@pytest.fixture(autouse=True)
def no_parsing_in_event_loop(monkeypatch):
    """Fail every test in which the reader's answer is parsed in the event loop."""
    cozify = importlib.import_module("custom_components.sahkotaulu.sources.cozify")
    monkeypatch.setattr(cozify, "_load_json", _only_outside_event_loop(cozify._load_json))
    spot = importlib.import_module("custom_components.sahkotaulu.spot")
    monkeypatch.setattr(spot, "parse_answer", _only_outside_event_loop(spot.parse_answer))
    prices = importlib.import_module("custom_components.sahkotaulu.price_list")
    monkeypatch.setattr(prices, "parse", _only_outside_event_loop(prices.parse))


@pytest.fixture(autouse=True)
def bundled_prices():
    """Begin and end every test with the transfer prices that come with the integration."""
    tariffs = importlib.import_module("custom_components.sahkotaulu.transfer_tariffs")
    tariffs.use(tariffs.BUNDLED)
    yield
    tariffs.use(tariffs.BUNDLED)


@pytest.fixture(autouse=True)
def _custom(enable_custom_integrations, hass_storage):
    """Let Home Assistant load the integration, and keep what it stores out of the disk."""


@pytest.fixture
def reader(aioclient_mock):
    """Answer like a Cozify HAN whose stream is not available."""
    base = f"http://{HOST}"
    aioclient_mock.get(f"{base}/han", json={"uuid": UUID, "name": "Cozify-HAN-123", "model": "HAN", "version": "1.0.1.21"})
    aioclient_mock.get(f"{base}/configuration", json={"m": {"f": 35}})
    aioclient_mock.get(f"{base}/history/hourly", json={"t": [], "i": [], "f": []})
    aioclient_mock.get(f"{base}/sse", status=503)
    aioclient_mock.get(f"{base}/meter", json=METER)
    prices = importlib.import_module("custom_components.sahkotaulu.price_list")
    aioclient_mock.get(prices.URL, status=404)
    aioclient_mock.get(f"{base}/prices", json={"price": 14.0, "currency": "EUR", "prices": []})
    return aioclient_mock


@pytest.fixture
def entry(hass):
    """Return a Cozify HAN entry."""
    entry = MockConfigEntry(
        domain="sahkotaulu",
        title="Mittari",
        unique_id=UUID,
        data={"source": "cozify_han", "role": "main", "host": HOST},
        options={"main_fuse": 25, "hour_limit": 8.0},
    )
    entry.add_to_hass(hass)
    return entry
