"""Temperatures of the Finnish Meteorological Institute. No test touches the real service."""

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from custom_components.sahkotaulu.fmi import ERROR, RETRY, URL, FmiWeather, async_forget, parse_days, parse_stations
from custom_components.sahkotaulu.sources import SourceError

FINLAND = ZoneInfo("Europe/Helsinki")
STATIONS = {
    "1": ("Etelä", 60.2, 24.9, "1.4"),
    "2": ("Lähin, ei mittausta", 61.0, 24.1, "NaN"),
    "3": ("Lähellä", 61.1, 24.3, "-2.0"),
}


def stations_xml(stations=STATIONS):
    points = "".join(
        f'<gml:Point gml:id="point-{key}"><gml:name>{name}</gml:name><gml:pos>{lat} {lon} </gml:pos></gml:Point>'
        for key, (name, lat, lon, _) in stations.items()
    )
    places = "\n".join(f"{lat} {lon}  1798588800" for _, lat, lon, _ in stations.values())
    values = "\n".join(value for *_, value in stations.values())
    return (
        '<r xmlns:gml="http://www.opengis.net/gml/3.2" xmlns:gmlcov="http://www.opengis.net/gmlcov/1.0">'
        f"{points}<gmlcov:positions>\n{places}\n</gmlcov:positions>"
        f"<gml:doubleOrNilReasonTupleList>\n{values}\n</gml:doubleOrNilReasonTupleList></r>"
    )


def days_xml(first, last, value=-5.0, missing=()):
    rows = "".join(
        f"<b:BsWfsElement><b:Time>{day}T00:00:00Z</b:Time><b:ParameterName>tday</b:ParameterName>"
        f"<b:ParameterValue>{'NaN' if day in missing else value}</b:ParameterValue></b:BsWfsElement>"
        for day in (first + timedelta(days=n) for n in range((last - first).days + 1))
    )
    return f'<r xmlns:b="http://xml.fmi.fi/schema/wfs/2.0">{rows}</r>'


class Service:
    """Answers like the open data service and remembers the questions."""

    def __init__(self, mock):
        self.asked, self.missing, self.status, self.stations = [], set(), 200, STATIONS
        self.mock = mock
        mock.get(URL, side_effect=self.answer)

    async def answer(self, method, url, data):
        from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMockResponse

        query = dict(url.query)
        self.asked.append(query)
        first, last = (date.fromisoformat(query[key][:10]) for key in ("starttime", "endtime"))
        text = days_xml(first, last, missing=self.missing) if "fmisid" in query else stations_xml(self.stations)
        return AiohttpClientMockResponse(method, url, status=self.status, text=text)


@pytest.fixture
async def service(hass, aioclient_mock, freezer):
    await hass.config.async_set_time_zone("Europe/Helsinki")
    hass.config.latitude, hass.config.longitude = 61.01, 24.12
    freezer.move_to(datetime(2026, 12, 29, 10, 5, tzinfo=FINLAND))
    return Service(aioclient_mock)


@pytest.fixture
def clock(monkeypatch):
    """Move the clock of the waits by hand."""
    now = [1000.0]
    monkeypatch.setattr("custom_components.sahkotaulu.fmi.time.monotonic", lambda: now[0])
    return now


def test_answers_that_are_not_data():
    for parse in (parse_stations, parse_days):
        with pytest.raises(SourceError):
            parse(b"<html>")
    assert parse_stations(b"<r/>") == []
    assert parse_days(days_xml(date(2026, 1, 1), date(2026, 1, 2), missing={date(2026, 1, 1)}).encode()) == {
        date(2026, 1, 2): -5.0
    }


async def test_nearest_station_without_telling_the_home(hass, service, clock):
    weather = FmiWeather(hass)
    result = await weather.async_days(30)
    assert (result["station"], result["near"]) == ("Lähellä", True)
    assert 10 < result["distance"] < 20
    assert len(result["days"]) == 30
    # The days start at the midnight of the home, as in the statistics
    assert result["days"][-1] == (datetime(2026, 12, 28, tzinfo=FINLAND).timestamp() * 1000, -5.0)
    assert [query.get("fmisid") for query in service.asked] == [None, "3"]
    assert not any("24.12" in str(query) or "61.01" in str(query) for query in service.asked)
    # The same days are not asked for again
    await weather.async_days(30)
    assert len(service.asked) == 2


async def test_longer_time_in_parts(hass, service, clock):
    weather = FmiWeather(hass)
    await weather.async_days(30)
    result = await weather.async_days(730)
    assert len(result["days"]) == 730
    spans = [(date.fromisoformat(q["starttime"][:10]), date.fromisoformat(q["endtime"][:10])) for q in service.asked[2:]]
    assert all((last - first).days < 372 for first, last in spans)
    assert spans[-1][1] == date(2026, 11, 28)


async def test_yesterday_is_asked_again(hass, service, clock):
    yesterday = date(2026, 12, 28)
    service.missing = {yesterday}
    weather = FmiWeather(hass)
    assert len((await weather.async_days(30))["days"]) == 29
    service.missing = set()
    clock[0] += RETRY - 1
    assert len((await weather.async_days(30))["days"]) == 29
    clock[0] += 1
    assert len((await weather.async_days(30))["days"]) == 30
    assert service.asked[-1]["starttime"].startswith("2026-12-27")


async def test_errors(hass, service, clock, freezer):
    service.status = 503
    weather = FmiWeather(hass)
    for _ in range(2):
        with pytest.raises(SourceError):
            await weather.async_days(30)
    assert len(service.asked) == 1
    service.status = 200
    clock[0] += ERROR
    assert len((await weather.async_days(30))["days"]) == 30
    # Known days stay when the service fails later
    service.status = 503
    freezer.move_to(datetime(2026, 12, 30, 10, 5, tzinfo=FINLAND))
    clock[0] += 86400
    assert len((await weather.async_days(30))["days"]) == 29


async def test_station_that_went_silent(hass, service, clock, freezer):
    weather = FmiWeather(hass)
    await weather.async_days(30)
    service.stations = {"1": STATIONS["1"]}
    service.missing = {date(2026, 12, 29) + timedelta(days=n) for n in range(9)}
    freezer.move_to(datetime(2027, 1, 5, 10, 5, tzinfo=FINLAND))
    clock[0] += 7 * 86400
    result = await weather.async_days(30)
    assert result["station"] == "Etelä"


async def test_home_outside_finland(hass, entry, reader, service, hass_ws_client):
    hass.config.latitude, hass.config.longitude = 52.5, 13.4
    from custom_components.sahkotaulu.fmi import async_register

    async_register(hass)
    client = await hass_ws_client(hass)
    for number in (1, 2):
        await client.send_json({"id": number, "type": "sahkotaulu/fmi", "days": 30})
        answer = await client.receive_json()
        assert answer["success"]
        assert (answer["result"]["near"], answer["result"]["days"]) == (False, [])
    assert len(service.asked) == 1


async def test_days_stay_over_a_restart(hass, service, clock, hass_storage):
    before = await FmiWeather(hass).async_days(30)
    asked = len(service.asked)
    service.status = 503
    assert await FmiWeather(hass).async_days(30) == before
    assert len(service.asked) == asked
    # A home that moved does not get the days of the old station
    hass.config.latitude = 60.2
    with pytest.raises(SourceError):
        await FmiWeather(hass).async_days(30)
    await async_forget(hass)
    assert "sahkotaulu_fmi" not in hass_storage


@pytest.mark.parametrize("saved", [[1], {"home": [1, 2]}, {"home": 5}])
async def test_saved_days_that_cannot_be_read(hass, service, clock, hass_storage, saved):
    hass_storage["sahkotaulu_fmi"] = {"version": 1, "minor_version": 1, "data": saved}
    assert len((await FmiWeather(hass).async_days(30))["days"]) == 30
