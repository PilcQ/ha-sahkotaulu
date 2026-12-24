"""Shared test helpers. No test touches a real reader."""

import json
from pathlib import Path

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

HOST = "192.0.2.10"
UUID = "7f2f8c1e-2c6d-4a25-b2b1-6f6a27d5f5de"
METER = json.loads((Path(__file__).parent / "fixtures" / "meter.json").read_text())


@pytest.fixture(autouse=True)
def _custom(enable_custom_integrations):
    """Let Home Assistant load the integration."""


@pytest.fixture
def reader(aioclient_mock):
    """Answer like a Cozify HAN whose stream is not available."""
    base = f"http://{HOST}"
    aioclient_mock.get(f"{base}/han", json={"uuid": UUID, "name": "Cozify-HAN-123", "model": "HAN", "version": "1.0.1.21"})
    aioclient_mock.get(f"{base}/configuration", json={"m": {"f": 35}})
    aioclient_mock.get(f"{base}/history/hourly", json={"t": [], "i": [], "f": []})
    aioclient_mock.get(f"{base}/sse", status=503)
    aioclient_mock.get(f"{base}/meter", json=METER)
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
