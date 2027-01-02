"""Spot prices from the reader and the web services. No test touches a real service."""

import json
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
from homeassistant.const import STATE_UNAVAILABLE
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.sahkotaulu.sources import SourceError
from custom_components.sahkotaulu.spot import URLS, SpotMarket, chosen_sources, parse_answer

from .conftest import HOST
from .test_integration import options, setup, state

FIRST, SECOND = URLS["porssisahko"], URLS["spot_hinta"]
FINLAND = ZoneInfo("Europe/Helsinki")
FIXTURES = Path(__file__).parent / "fixtures"


def rows(source, start, hours, cents):
    """Answer of a service with quarters from a Finnish time on."""
    begin = datetime.fromisoformat(start).replace(tzinfo=FINLAND).timestamp()
    times = [datetime.fromtimestamp(begin + n * 900, FINLAND) for n in range(hours * 4)]
    if source == FIRST:
        utc = [t.astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%S.000Z") for t in times]
        return {"prices": [{"price": cents, "startDate": t, "endDate": t} for t in reversed(utc)]}
    return [{"Rank": 1, "DateTime": t.isoformat(), "PriceNoTax": 9, "PriceWithTax": cents / 100} for t in times]


@pytest.fixture
async def home(hass, freezer):
    """Return a main meter made of a sensor, with the spot price."""
    await hass.config.async_set_time_zone("Europe/Helsinki")
    hass.config.country = "FI"
    freezer.move_to(datetime(2026, 12, 29, 10, 5, tzinfo=FINLAND))
    hass.states.async_set("sensor.relay", "1500", {"unit_of_measurement": "W"})
    entry = MockConfigEntry(
        domain="sahkotaulu",
        title="Rele",
        data={"source": "entities", "role": "main", "power": "sensor.relay"},
        options={"main_fuse": 25, "hour_limit": 8.0, "price_source": "spot", "price_extra": 0.5},
    )
    entry.add_to_hass(hass)
    return entry


def calls(mock, url):
    return sum(str(call[1]) == url for call in mock.mock_calls)


async def later(hass, freezer, entry, moment):
    """Go to a time of the same day and update the prices."""
    freezer.move_to(datetime.combine(datetime(2026, 12, 29), datetime.strptime(moment, "%H:%M").time(), FINLAND))
    await entry.runtime_data.prices.async_refresh()
    await hass.async_block_till_done()


@pytest.mark.parametrize(("source", "file"), [("porssisahko", "porssisahko.json"), ("spot_hinta", "spot_hinta.json")])
def test_real_answers(source, file):
    """Both services give the same prices of the same hour, with VAT."""
    slots = parse_answer(source, (FIXTURES / file).read_bytes())
    first = datetime(2026, 12, 29, 1, 0, tzinfo=FINLAND).timestamp()
    assert [start for start, _ in slots] == [first + n * 900 for n in range(4)]
    assert [price for _, price in slots] == pytest.approx([0.01372, 0.01807, 0.02302, 0.02206], abs=0.00002)


@pytest.mark.parametrize("source", list(URLS))
@pytest.mark.parametrize(
    "raw", [b"", b"<html>", b"null", b"[]", b"[1]", b"{}", b'{"prices": []}', b'{"prices": [{}]}', b"\xff"]
)
def test_bad_answers(source, raw):
    with pytest.raises(SourceError):
        parse_answer(source, raw)


@pytest.mark.parametrize("row", [{"price": None}, {"price": True}, {"startDate": "2026-12-29T00:00:00"}, {"startDate": 5}])
def test_bad_rows(row):
    good = {"price": 1, "startDate": "2026-12-29T00:00:00.000Z"}
    with pytest.raises(SourceError):
        parse_answer("porssisahko", json.dumps({"prices": [good | row]}).encode())


async def test_first_source(hass, aioclient_mock, home):
    """A home without a Cozify HAN gets the price, and one request is enough for the morning."""
    aioclient_mock.get(FIRST, json=rows(FIRST, "2026-12-29 01:00", 24, 7))
    await setup(hass, home)
    price = state(hass, "price", uid=home.entry_id)
    assert float(price.state) == pytest.approx(0.075)
    assert price.attributes["origin"] == "spot_porssisahko" and price.attributes["backup"] is False
    assert price.attributes["margin"] == 0.005 and len(price.attributes["slots"]) == 96
    await home.runtime_data.prices.async_refresh()
    assert calls(aioclient_mock, FIRST) == 1 and calls(aioclient_mock, SECOND) == 0


async def test_backup_when_the_first_fails(hass, aioclient_mock, home):
    aioclient_mock.get(FIRST, status=500)
    aioclient_mock.get(SECOND, json=rows(SECOND, "2026-12-29 00:00", 24, 8))
    await setup(hass, home)
    price = state(hass, "price", uid=home.entry_id)
    assert float(price.state) == pytest.approx(0.085)
    assert price.attributes["origin"] == "spot_spot_hinta" and price.attributes["backup"] is True


async def test_old_prices_of_the_first_are_not_enough(hass, aioclient_mock, home):
    """A service that answers with yesterday has no price for this moment."""
    aioclient_mock.get(FIRST, json=rows(FIRST, "2026-12-28 01:00", 24, 7))
    aioclient_mock.get(SECOND, json=rows(SECOND, "2026-12-29 00:00", 24, 8))
    await setup(hass, home)
    assert state(hass, "price", uid=home.entry_id).attributes["origin"] == "spot_spot_hinta"


async def test_both_fail(hass, aioclient_mock, home):
    """No price is invented, and the meter works."""
    aioclient_mock.get(FIRST, exc=TimeoutError())
    aioclient_mock.get(SECOND, status=429)
    await setup(hass, home)
    assert float(state(hass, "power_import", uid=home.entry_id).state) == 1500
    price = state(hass, "price", uid=home.entry_id)
    assert price is None or price.state == STATE_UNAVAILABLE


async def test_prices_of_tomorrow(hass, aioclient_mock, home, freezer):
    """Tomorrow is asked in the afternoon, and the backup only when the first one is late."""
    aioclient_mock.get(FIRST, json=rows(FIRST, "2026-12-29 01:00", 24, 7))
    aioclient_mock.get(SECOND, json=rows(SECOND, "2026-12-29 00:00", 48, 8))
    await setup(hass, home)
    await later(hass, freezer, home, "13:50")
    assert calls(aioclient_mock, FIRST) == 1
    await later(hass, freezer, home, "14:20")
    assert calls(aioclient_mock, FIRST) == 2 and calls(aioclient_mock, SECOND) == 0
    await later(hass, freezer, home, "15:10")
    assert calls(aioclient_mock, FIRST) == 3 and calls(aioclient_mock, SECOND) == 1
    price = state(hass, "price", uid=home.entry_id)
    # Today is still that of the first source, and the missing hours came from the backup
    assert price.attributes["origin"] == "spot_porssisahko"
    slots = price.attributes["slots"]
    assert len(slots) == 192 and slots[0][1] == pytest.approx(0.085) and slots[10][1] == pytest.approx(0.075)
    await later(hass, freezer, home, "18:00")
    assert calls(aioclient_mock, FIRST) == 3 and calls(aioclient_mock, SECOND) == 1


async def test_reload_does_not_ask_again(hass, aioclient_mock, home):
    aioclient_mock.get(FIRST, json=rows(FIRST, "2026-12-29 01:00", 24, 7))
    await setup(hass, home)
    assert await hass.config_entries.async_reload(home.entry_id)
    await hass.async_block_till_done()
    assert calls(aioclient_mock, FIRST) == 1


def spot_choices(form, field):
    return next(value.config["options"] for key, value in form["data_schema"].schema.items() if key == field)


async def test_settings_without_a_reader(hass, aioclient_mock, home):
    aioclient_mock.get(FIRST, json=rows(FIRST, "2026-12-29 01:00", 24, 7))
    aioclient_mock.get(SECOND, json=rows(SECOND, "2026-12-29 00:00", 24, 8))
    hass.config_entries.async_update_entry(home, options={"main_fuse": 25, "hour_limit": 8.0})
    await setup(hass, home)
    r = await hass.config_entries.options.async_init(home.entry_id)
    r = await hass.config_entries.options.async_configure(r["flow_id"], {"next_step_id": "price"})
    assert spot_choices(r, "price_source") == ["spot", "sensor", "fixed", "none"]
    r = await hass.config_entries.options.async_configure(r["flow_id"], {"price_source": "spot"})
    assert spot_choices(r, "spot_first") == ["porssisahko", "spot_hinta"]
    same = {"spot_first": "spot_hinta", "spot_backup": "spot_hinta", "price_extra": 0.4}
    r = await hass.config_entries.options.async_configure(r["flow_id"], same)
    assert r["errors"] == {"spot_backup": "same_source"}
    await hass.config_entries.options.async_configure(r["flow_id"], same | {"spot_backup": "porssisahko"})
    await hass.async_block_till_done()
    price = state(hass, "price", uid=home.entry_id)
    assert float(price.state) == pytest.approx(0.084) and price.attributes["origin"] == "spot_spot_hinta"
    assert price.attributes["backup"] is False


async def test_not_offered_abroad(hass, reader, entry):
    await setup(hass, entry)
    hass.config.country = "SE"
    r = await hass.config_entries.options.async_init(entry.entry_id)
    r = await hass.config_entries.options.async_configure(r["flow_id"], {"next_step_id": "price"})
    assert spot_choices(r, "price_source") == ["cozify", "sensor", "fixed"]


async def test_reader_is_the_first_choice(hass, reader, entry, home):
    """The spot prices of the reader are used also when a fixed price is chosen in it."""
    start = datetime(2026, 12, 29, tzinfo=FINLAND).timestamp() * 1000
    slots = [[start + n * 900000, 6] for n in range(96)]
    reader.clear_requests()
    base = f"http://{HOST}"
    reader.get(f"{base}/han", json={"uuid": "x"})
    reader.get(f"{base}/configuration", json={"s": False, "p": 14})
    reader.get(f"{base}/history/hourly", status=503)
    reader.get(f"{base}/sse", status=503)
    reader.get(f"{base}/meter", json=json.loads((FIXTURES / "meter.json").read_text()))
    reader.get(f"{base}/prices", json={"price": 14.0, "currency": "EUR", "prices": slots})
    reader.get(FIRST, json=rows(FIRST, "2026-12-29 01:00", 24, 7))
    await setup(hass, entry)
    hass.config.country = "FI"
    choice = {"spot_first": "cozify", "spot_backup": "porssisahko", "price_extra": 0}
    await options(hass, entry, {"next_step_id": "price"}, {"price_source": "spot"}, choice)
    price = state(hass, "price")
    assert float(price.state) == pytest.approx(0.06) and price.attributes["origin"] == "spot_cozify"
    # Another meter of the same home can use the reader too
    assert chosen_sources(hass, home.options) == ("cozify", "porssisahko")
    assert state(hass, "price", uid=home.entry_id).attributes["origin"] == "spot_cozify"
    # Without the reader the web services take over
    await hass.config_entries.async_remove(entry.entry_id)
    assert chosen_sources(hass, choice) == ("porssisahko", "spot_hinta")


async def test_fixed_reader_without_slots_uses_the_backup(hass, reader, entry, home):
    reader.get(FIRST, json=rows(FIRST, "2026-12-29 01:00", 24, 7))
    hass.config_entries.async_update_entry(entry, options={**entry.options, "price_source": "spot"})
    await setup(hass, entry)
    price = state(hass, "price")
    assert float(price.state) == pytest.approx(0.07) and price.attributes["backup"] is True


async def test_quarters_do_not_go_inside_an_hour(hass, home):
    """Hourly prices of the first source are not mixed with the quarters of the backup."""
    market = SpotMarket(hass, home, None)
    hour = datetime(2026, 12, 29, 10, tzinfo=FINLAND).timestamp()
    market._add("porssisahko", ((hour, 0.1), (hour + 3600, 0.2)), over=True)
    market._add("spot_hinta", tuple((hour + n * 900, 0.9) for n in range(12)), over=False)
    assert market._slots[:3] == ((hour, 0.1), (hour + 3600, 0.2), (hour + 7200, 0.9)) and len(market._slots) == 6
    assert market.source == "porssisahko"


async def test_diagnostics_have_no_address(hass, aioclient_mock, home, caplog):
    aioclient_mock.get(FIRST, exc=TimeoutError())
    aioclient_mock.get(SECOND, status=500)
    await setup(hass, home)
    assert "https://api." not in str(home.runtime_data.prices.last_exception)
    assert timedelta(minutes=5) == home.runtime_data.prices.update_interval


async def restart(hass, entry):
    """Forget what is only in memory."""
    await hass.config_entries.async_unload(entry.entry_id)
    hass.data.pop("sahkotaulu_spot")
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_restart_during_an_outage_keeps_the_prices(hass, aioclient_mock, home, hass_storage):
    aioclient_mock.get(FIRST, json=rows(FIRST, "2026-12-29T00:00", 24, 10))
    await hass.config_entries.async_setup(home.entry_id)
    await hass.async_block_till_done()
    before = home.runtime_data.prices.price
    assert before is not None
    aioclient_mock.clear_requests()
    aioclient_mock.get(FIRST, exc=TimeoutError)
    aioclient_mock.get(SECOND, exc=TimeoutError)
    await restart(hass, home)
    prices = home.runtime_data.prices
    assert (prices.price, prices.spot.source, len(prices.slots)) == (before, "porssisahko", 96)
    await hass.config_entries.async_remove(home.entry_id)
    assert not [key for key in hass_storage if "spot" in key]


@pytest.mark.parametrize("saved", [[], {"slots": [["x"]]}, {"slots": 5}])
async def test_saved_prices_that_cannot_be_read(hass, aioclient_mock, home, hass_storage, saved):
    hass_storage[f"sahkotaulu_spot_{home.entry_id}"] = {"version": 1, "minor_version": 1, "data": saved}
    aioclient_mock.get(FIRST, json=rows(FIRST, "2026-12-29T00:00", 24, 10))
    await hass.config_entries.async_setup(home.entry_id)
    await hass.async_block_till_done()
    assert home.runtime_data.prices.price is not None


async def test_saved_prices_of_a_source_that_was_left(hass, aioclient_mock, home, hass_storage):
    start = datetime(2026, 12, 29, tzinfo=FINLAND).timestamp()
    data = {"slots": [[start + n * 900, 0.9, "somewhere"] for n in range(96)]}
    hass_storage[f"sahkotaulu_spot_{home.entry_id}"] = {"version": 1, "minor_version": 1, "data": data}
    aioclient_mock.get(FIRST, json=rows(FIRST, "2026-12-29T00:00", 24, 10))
    await hass.config_entries.async_setup(home.entry_id)
    await hass.async_block_till_done()
    assert home.runtime_data.prices.price < 0.5
