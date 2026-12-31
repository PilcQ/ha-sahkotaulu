"""Recognising appliances: jumps, teaching, questions and corrections."""

from datetime import UTC, datetime
from random import Random

import pytest

from custom_components.sahkotaulu.learn import PAUSE, TEACH_TIME, Learner, Load, guess

BASE = (300.0, 150.0, 200.0)
SAUNA = (2000.0, 2000.0, 2000.0)
KETTLE = (0.0, 2000.0, 0.0)
START = datetime(2026, 12, 1, 17, tzinfo=UTC).timestamp()


class Home:
    """Feeds readings every ten seconds."""

    def __init__(self) -> None:
        """Start with only the base load."""
        self.learner, self.now, self.on = Learner(), START, []

    def run(self, seconds: float, whole: bool = True) -> None:
        """Let time pass."""
        end = self.now + seconds
        while self.now < end:
            self.now += 10
            watts = tuple(BASE[n] + sum(load[n] for load in self.on) for n in range(3))
            self.learner.add(self.now, watts, whole)

    def use(self, load, seconds: float) -> None:
        """Run an appliance and rest a little."""
        self.on.append(load)
        self.run(seconds)
        self.on.remove(load)
        self.run(120)

    def teach(self, name, load) -> Load:
        """Teach like the user does."""
        self.run(60)
        self.learner.teach(name, self.now)
        self.on.append(load)
        self.run(60)
        found = self.learner.confirm()
        assert found
        return found


def test_nothing_is_known_at_first():
    """The first day names nothing."""
    home = Home()
    home.run(60)
    home.use(SAUNA, 1800)
    assert home.learner.appliances == []
    assert home.learner.questions(UTC) == []


def test_taught_appliance_is_recognised_and_counted():
    """A taught appliance is on and off with its jumps."""
    home = Home()
    sauna = home.teach("Kiuas", SAUNA)
    assert sauna.since is not None
    home.on.clear()
    home.run(60)
    assert sauna.since is None
    before = sauna.kwh
    home.on.append(KETTLE)
    home.run(60)
    assert sauna.since is None
    home.on.append(SAUNA)
    home.run(3600)
    assert sauna.since is not None
    assert abs(sauna.kwh - before - 6) < 0.1


def test_lesson_without_a_jump_expires():
    """The card must not wait for ever."""
    home = Home()
    home.learner.teach("Lämpöpumppu", home.now)
    home.run(TEACH_TIME + 20)
    assert home.learner.lesson.expired(home.now)
    assert home.learner.confirm() is None


def test_repeating_load_is_asked_and_can_be_named():
    """Unknown loads are asked about after some days, once."""
    home = Home()
    home.run(60)
    for _ in range(6):
        home.use(SAUNA, 3600)
        home.run(23 * 3600 - 120)
    (question,) = home.learner.questions(UTC)
    assert guess(question, UTC) == "sauna"
    assert home.learner.name(question.id, "Kiuas").name == "Kiuas"
    assert home.learner.questions(UTC) == []
    home.on.append(SAUNA)
    home.run(60)
    assert home.learner.appliances[0].since is not None


def test_ignored_load_is_not_asked_again():
    """The answer 'I don't know' is remembered, also over a restart."""
    home = Home()
    home.run(60)
    for _ in range(6):
        home.use(SAUNA, 3600)
        home.run(23 * 3600 - 120)
    home.learner.questions(UTC)[0].hidden = True
    restored = Learner()
    restored.restore(home.learner.as_dict(), home.now)
    assert restored.questions(UTC) == []
    assert restored.findings


def test_load_left_in_the_background_is_quiet_until_taken_back():
    """It explains its own steps, but nothing is counted, and nothing new is found or asked."""
    home = Home()
    kettle = home.teach("Vedenkeitin", KETTLE)
    home.on.clear()
    home.run(60)
    assert home.learner.mute(kettle, True)
    before = kettle.kwh
    for _ in range(4):
        home.use(KETTLE, 240)
        home.run(3 * 3600)
    assert kettle.kwh == before
    assert home.learner.findings == [] and home.learner.background == [kettle]
    copy = Learner()
    copy.restore(home.learner.as_dict(), home.now)
    assert copy.background[0].muted
    assert home.learner.mute(kettle, False)
    home.use(KETTLE, 240)
    assert kettle.kwh > before and home.learner.background == []


def test_unknown_load_left_in_the_background_can_be_asked_again():
    """An unknown load stays away from the questions until the user takes it back."""
    home = Home()
    for _ in range(4):
        home.use(KETTLE, 240)
        home.run(24 * 3600)
    load = home.learner.questions(UTC)[0]
    home.learner.mute(load, True)
    home.use(KETTLE, 240)
    assert home.learner.questions(UTC) == [] and len(home.learner.findings) == 1
    home.learner.mute(load, False)
    assert home.learner.questions(UTC) == [load]


@pytest.mark.parametrize("levels", [(500.0, 1000.0, 2200.0), (500.0, 1000.0, 1500.0), (750.0, 1250.0, 2000.0)])
def test_appliance_with_power_levels_as_a_group(levels):
    """Levels taught one by one give the right power also when one changes straight to another."""
    home = Home()
    home.run(60)
    home.learner.teach("Ilmastointi", home.now, parts=True)
    for level in levels:
        home.use((level, 0.0, 0.0), 40)
    unit = home.learner.confirm()
    assert unit
    home.run(60)
    for n in (1, 2, 1, None, 2, 0, 1, 0, 2, None):
        home.on[:] = [] if n is None else [(levels[n], 0.0, 0.0)]
        home.run(1200)
        assert abs(unit.power - (0 if n is None else levels[n])) < 1
    assert home.learner.findings == []


def test_wrong_takes_back_the_energy_of_this_run():
    """A correction undoes the current run only."""
    home = Home()
    sauna = home.teach("Kiuas", SAUNA)
    home.run(1800)
    assert sauna.kwh > 2.9
    home.learner.wrong(sauna)
    assert sauna.since is None
    assert sauna.kwh < 0.05


def test_missed_switch_off_is_noticed_but_not_behind_own_production():
    """A phase that takes too little proves that the appliance is off."""
    home = Home()
    sauna = home.teach("Kiuas", SAUNA)
    home.learner.add(home.now + 10, (900.0, 900.0, 900.0), whole=False)
    assert sauna.since is not None
    for later in (20, 30):
        home.learner.add(home.now + later, (900.0, 900.0, 900.0), whole=True)
    assert sauna.since is None


def test_nobody_knows_what_is_on_after_a_long_break():
    """State survives a quick restart only."""
    home = Home()
    home.teach("Kiuas", SAUNA)
    for wait, on in ((60, True), (3600, False)):
        learner = Learner()
        learner.restore(home.learner.as_dict(), home.now + wait)
        assert (learner.appliances[0].since is not None) is on


def test_oven_is_not_called_a_kettle():
    """A thermostat that switches again and again is a cooker."""
    runs = [[START + day * 86400 + n * 180, 60.0] for day in range(3) for n in range(8)]
    assert guess(Load((0.0, 1900.0, 0.0), runs=runs), UTC) == "stove"
    runs = [[START + day * 43200, 170.0] for day in range(8)]
    assert guess(Load((0.0, 1900.0, 0.0), runs=runs), UTC) == "kettle"


PLATES = ((0.0, 1000.0, 0.0), (0.0, 1800.0, 0.0), (0.0, 0.0, 1200.0))


def cooker(home: Home) -> Load:
    """Teach a cooker plate by plate."""
    home.run(60)
    home.learner.teach("Liesi", home.now, parts=True)
    for plate in PLATES:
        home.use(plate, 40)
    found = home.learner.confirm()
    assert found
    return found


def test_plates_are_taught_in_one_round():
    """Every plate becomes a part of one appliance, and a plate that comes again is not a new one."""
    home = Home()
    home.run(60)
    home.learner.teach("Liesi", home.now, parts=True)
    for plate in (*PLATES, PLATES[0]):
        home.use(plate, 40)
    assert home.learner.lesson.parts[0].since is None
    stove = home.learner.confirm()
    assert home.learner.appliances == [stove]
    assert [round(part.total) for part in stove.parts] == [1000, 1800, 1200]
    assert round(stove.total) == 4000


def test_cooker_runs_over_the_pauses_of_the_thermostat():
    """The state does not flicker, but the energy counts only what was used."""
    home = Home()
    stove = cooker(home)
    home.run(700)
    assert stove.since is None
    before = stove.kwh
    for _ in range(5):
        home.on.append(PLATES[1])
        home.run(60)
        assert stove.since is not None
        assert round(stove.power) == 1800
        home.on.clear()
        home.run(240)
        assert stove.since is not None
        assert stove.power == 0
    assert abs(stove.kwh - before - 5 * 1.8 / 60) < 0.03
    home.run(700)
    assert stove.since is None
    assert 1200 < stove.runs[-1][1] < 1300


def test_two_plates_together_and_equal_plates():
    """Together the parts give the power of the cooker, also when two plates are alike."""
    home = Home()
    stove = cooker(home)
    for plate in PLATES:
        home.on.append(plate)
        home.run(60)
    assert round(stove.power) == 4000
    home.on.append(PLATES[0])
    home.run(60)
    assert round(stove.power) == 5000
    home.on.remove(PLATES[0])
    home.run(60)
    assert round(stove.power) == 4000


def test_missed_switch_off_of_a_plate():
    """Two plates cannot be on when the phase carries only one of them."""
    home = Home()
    stove = cooker(home)
    home.on.append(PLATES[1])
    home.run(60)
    stove.parts[0].start(home.now)
    home.run(10)
    assert [part.since is not None for part in stove.parts] == [False, True, False]


def test_old_appliance_gets_parts_and_keeps_its_energy():
    """The appliance that was stored before parts existed becomes the first part."""
    old = {
        "id": "a1",
        "name": "Liesi",
        "watts": [0, 1000, 0],
        "seen": 5,
        "since": None,
        "kwh": 12.5,
        "runs": [],
        "hidden": False,
    }
    home = Home()
    home.learner.restore({"saved": home.now, "appliances": [old], "findings": []}, home.now)
    stove = home.learner.appliances[0]
    home.run(60)
    home.learner.teach("Liesi", home.now, parts=True, load_id="a1")
    home.use(PLATES[0], 40)
    assert home.learner.lesson.familiar is False
    assert home.learner.lesson.parts == []
    home.use(PLATES[1], 40)
    assert home.learner.confirm() is stove
    assert (stove.id, len(stove.parts)) == ("a1", 2)
    assert stove.kwh >= 12.5
    again = Learner()
    again.restore(home.learner.as_dict(), home.now)
    assert [round(part.total) for part in again.appliances[0].parts] == [1000, 1800]


def test_load_during_cooking_is_asked_as_a_part():
    """A forgotten plate is offered to the cooker, another load is not."""
    home = Home()
    stove = cooker(home)
    fourth = (2200.0, 0.0, 0.0)
    for _ in range(4):
        home.on.append(PLATES[0])
        home.run(300)
        home.use(fourth, 200)
        home.on.clear()
        home.run(5 * 3600)
        home.use(SAUNA, 3000)
        home.run(18 * 3600)
    asked = {round(load.total): home.learner.part_of(load) for load in home.learner.questions(UTC)}
    assert asked == {2200: stove, 6000: None}
    plate = next(load for load in home.learner.questions(UTC) if round(load.total) == 2200)
    assert home.learner.join(plate, stove)
    assert len(stove.parts) == 4
    home.on.append(fourth)
    home.run(60)
    assert round(stove.power) == 2200


def test_wrong_and_long_break_with_parts():
    """A correction and a break reach the parts too."""
    home = Home()
    stove = cooker(home)
    before = stove.kwh
    home.run(700)
    home.on.append(PLATES[1])
    home.run(600)
    learner = Learner()
    learner.restore(home.learner.as_dict(), home.now + 3600)
    assert learner.appliances[0].power == 0
    home.learner.wrong(stove)
    assert stove.since is None
    assert stove.power == 0
    assert abs(stove.kwh - before) < 0.01


def test_round_can_go_on_after_a_break():
    """Nothing is added when nobody listens, and what was found stays."""
    home = Home()
    home.run(60)
    home.learner.teach("Liesi", home.now, parts=True)
    home.use(PLATES[0], 40)
    home.run(TEACH_TIME + 60)
    home.use(PLATES[1], 40)
    assert len(home.learner.lesson.parts) == 1
    assert home.learner.go_on(home.now)
    home.use(PLATES[2], 40)
    assert len(home.learner.lesson.parts) == 2


def test_group_of_entities_and_a_recognised_part():
    """Lamps and a taught load are one appliance. Lamps switch it off at once, a thermostat does not."""
    home = Home()
    power = {"light.a": 0.0, "sensor.b": None}
    home.learner.read = lambda part: power[part.entity]
    home.run(60)
    lights = home.learner.gather("Valaistus", {"light.a": 40.0, "sensor.b": None})
    assert not lights.leaves
    assert home.learner.gather("Toinen", {"light.a": 40.0}) is None
    power["light.a"] = 40.0
    home.run(3600)
    assert lights.power == 40
    assert abs(lights.kwh - 0.04) < 0.001
    power["light.a"] = 0.0
    home.run(20)
    assert lights.since is None
    home.use(PLATES[1], 60)
    assert lights.power == 0
    heater = home.teach("Lattia", PLATES[1])
    assert home.learner.join(heater, lights)
    power["sensor.b"] = 100.0
    home.run(20)
    assert round(lights.power) == 1900
    home.on.clear()
    power["sensor.b"] = 0.0
    home.run(60)
    assert lights.since is not None
    home.run(PAUSE + 20)
    assert lights.since is None
    again = Learner()
    again.restore(home.learner.as_dict(), home.now)
    assert [part.entity for part in again.appliances[0].parts] == ["light.a", "sensor.b", None]


def pump_run(home: Home) -> None:
    """Run a compressor whose power creeps up a fifth on every phase."""
    for n in range(130):
        home.on = [(1000.0 + 1.6 * n,) * 3]
        home.run(10)
    home.on = []
    home.run(7000)


def test_heat_pump_that_starts_by_itself_is_found_and_named():
    """Its runs are one unknown load, the switch-off is seen and the energy is close."""
    home = Home()
    home.run(60)
    for _ in range(14):
        pump_run(home)
    (pump,) = home.learner.findings
    assert len(pump.runs) == 14
    assert all(1200 < length < 1400 for _, length in pump.runs)
    assert guess(pump, UTC) == "pump"
    assert pump in home.learner.questions(UTC)
    home.learner.name(pump.id, "Lämpöpumppu")
    before = pump.kwh
    pump_run(home)
    real = 3 * sum(1000 + 1.6 * n for n in range(130)) * 10 / 3.6e6
    assert abs(pump.kwh - before - real) < 0.05 * real
    again = Learner()
    again.restore(home.learner.as_dict(), home.now)
    assert again.appliances[0].drop is not None


def test_creeping_load_is_told_from_another_one_during_its_run():
    """A kettle that runs during the compressor does not end the run."""
    home = Home()
    home.run(60)
    for n in range(130):
        home.on = [(1000.0 + 1.6 * n,) * 3, *([KETTLE] if 40 <= n < 60 else [])]
        home.run(10)
        if n > 5:
            assert any(load.since and min(load.watts) > 900 for load in home.learner.findings)
    home.on = []
    home.run(100)
    assert all(load.since is None for load in home.learner.findings)


def test_runs_are_remembered_for_a_week():
    """The memory of a load that switches often does not grow without an end."""
    load = Load(KETTLE)
    for n in range(300):
        load.start(START + n * 600)
        load.stop(START + n * 600 + 60)
    assert len(load.runs) == 100
    load.start(START + 30 * 86400)
    load.stop(START + 30 * 86400 + 60)
    assert len(load.runs) == 30


def test_load_that_runs_around_the_clock_is_asked_the_same_day():
    """Three runs over four hours are enough, three in a row are not."""
    learner = Learner()
    learner.findings = [Load(SAUNA, runs=[[START + n * hours * 3600, 1300] for n in range(3)]) for hours in (1, 2.5)]
    assert learner.questions(UTC) == [learner.findings[1]]


HEATER = (1950.0, 0.0, 0.0)


@pytest.mark.parametrize("gap", [-20, -10, 0, 10, 20, 30, 40])
def test_known_appliance_is_found_when_another_starts_at_the_same_time(gap):
    """Two jumps that melt into one still tell of a three-phase appliance, and the rest stays apart."""
    home = Home()
    sauna = home.teach("Kiuas", SAUNA)
    home.on.clear()
    home.run(300)
    first, second = (HEATER, SAUNA) if gap < 0 else (SAUNA, HEATER)
    home.on.append(first)
    home.run(abs(gap))
    home.on.append(second)
    home.run(60)
    assert sauna.since is not None
    (other,) = home.learner.findings
    assert other.since is not None
    assert abs(other.watts[0] - 1950) < 200
    home.on.remove(SAUNA)
    home.run(60)
    assert sauna.since is None
    assert other.since is not None


@pytest.mark.parametrize("step", [10, 20, 30])
def test_appliance_that_switches_on_phase_by_phase(step):
    """The phases of one appliance are not left as unknown loads of their own."""
    home = Home()
    sauna = home.teach("Kiuas", SAUNA)
    home.on.clear()
    home.run(300)
    for phase in range(3):
        home.on.append(tuple(2000.0 if n == phase else 0.0 for n in range(3)))
        home.run(step)
    home.run(60)
    assert sauna.since is not None
    assert home.learner.findings == []


def test_appliance_that_starts_during_a_break_of_the_readings():
    """The change of the level over a short break tells of a known appliance, over a long one of nothing."""
    for pause, found in ((120, True), (900, False)):
        home = Home()
        sauna = home.teach("Kiuas", SAUNA)
        home.on.clear()
        home.run(300)
        home.now += pause
        home.on.append(SAUNA)
        home.run(60)
        assert (sauna.since is not None) is found
        assert home.learner.findings == []


def test_similar_unknown_load_is_not_taken_for_a_known_one():
    """A smaller or a bigger three-phase load is still another one."""
    home = Home()
    sauna = home.teach("Kiuas", SAUNA)
    home.on.clear()
    home.run(300)
    for load in ((1500.0,) * 3, (2600.0,) * 3, (4000.0, 0.0, 0.0)):
        home.use(load, 300)
        assert sauna.since is None
    assert len(home.learner.findings) == 3


def test_compressor_starts_with_another_power_in_other_weather():
    """Two runs of one pump that start with a different power are one load."""
    home = Home()
    home.run(300)
    for start, end in ((900.0, 1100.0), (1050.0, 1250.0), (880.0, 1080.0)):
        for watts in range(int(start), int(end), 5):
            home.on = [(float(watts),) * 3]
            home.run(30)
        home.on = []
        home.run(600)
    (pump,) = home.learner.findings
    assert len(pump.runs) == 3


def test_known_appliance_is_found_when_the_other_one_stops():
    """A load that hid a known single-phase appliance tells of it when it switches off."""
    home = Home()
    kettle = home.teach("Vedenkeitin", KETTLE)
    home.on.clear()
    home.run(300)
    other = (0.0, 0.0, 2600.0)
    home.on = [KETTLE, other]
    home.run(120)
    assert kettle.since is None
    home.on = [KETTLE]
    home.run(60)
    assert kettle.since is not None
    assert all(load.since is None for load in home.learner.findings)


def test_other_load_pauses_while_the_known_one_stays_on():
    """The dishwasher heats, pauses and heats again during the sauna."""
    home = Home()
    sauna = home.teach("Kiuas", SAUNA)
    home.on.clear()
    home.run(300)
    home.on = [SAUNA, HEATER]
    for on in ([SAUNA, HEATER], [SAUNA], [SAUNA, HEATER], [SAUNA]):
        home.on = on
        home.run(90)
        assert sauna.since is not None
    (other,) = home.learner.findings
    assert len(other.runs) == 2


def test_what_an_appliance_needs_of_each_phase():
    """The highest power counts, and a part whose phase is not known leaves the need open."""
    assert Load(SAUNA).needs == SAUNA
    assert Load((1000.0, 1000.0, 1000.0), drop=(1200.0, 1200.0, 1200.0)).needs == (1200.0, 1200.0, 1200.0)
    assert Load((3000.0, 40.0, -30.0)).needs == (3000.0, 0.0, 0.0)
    cooker = Load((0.0, 0.0, 0.0), parts=[Load((1000.0, 0.0, 0.0)), Load((500.0, 1500.0, 0.0))])
    assert cooker.needs == (1500.0, 1500.0, 0.0)
    cooker.parts.append(Load((0.0, 0.0, 0.0), entity="light.hall"))
    assert cooker.needs is None


def test_thermostat_pause_is_not_the_end():
    """After one pause has been seen, the next ones are told apart from a switched-off appliance."""
    home = Home()
    sauna = home.teach("Kiuas", SAUNA)
    home.run(1200)
    home.on = []
    home.run(420)
    assert not sauna.paused  # nothing is known of its pauses yet
    home.on = [SAUNA]
    home.run(600)
    home.on = []
    home.run(480)
    assert sauna.since is None and sauna.paused
    again = Load.from_dict(sauna.as_dict())
    again.pause(home.now)
    assert again.paused  # also after a restart
    home.on = [SAUNA]
    home.run(600)
    assert not sauna.paused
    home.on = []
    home.run(900)
    assert not sauna.paused


def test_two_kettles_of_water_are_not_a_thermostat():
    """Short runs near each other are only short runs."""
    home = Home()
    kettle = home.teach("Vedenkeitin", KETTLE)
    home.on = []
    home.run(300)
    for _ in range(3):
        home.use(KETTLE, 90)
        assert not kettle.paused


def test_three_plates_that_start_together():
    """The step is the sum of all three, on one phase or on several."""
    home = Home()
    stove = cooker(home)
    home.run(700)
    home.on.extend(PLATES)
    home.run(300)
    assert [part.since is not None for part in stove.parts] == [True, True, True]
    home.on.clear()
    home.run(60)
    assert stove.power == 0
    assert home.learner.findings == []


def test_one_plate_goes_off_as_another_goes_on():
    """Thermostats cut in and out independently of each other."""
    home = Home()
    stove = cooker(home)
    home.run(700)
    home.on.append(PLATES[0])
    home.run(60)
    for off, on in ((0, 1), (1, 2), (2, 1), (1, 0)):
        home.on[:] = [PLATES[on]]
        home.run(60)
        assert [part.since is not None for part in stove.parts] == [n == on for n in range(3)], (off, on)
    home.on.clear()
    home.run(60)
    assert stove.power == 0
    assert home.learner.findings == []


def test_equal_plates_that_start_together_both_use_power():
    """They are one part, but the power of both is counted."""
    home = Home()
    stove = cooker(home)
    home.run(700)
    home.on.extend([PLATES[2], PLATES[2]])
    home.run(60)
    assert round(stove.power, -2) == 2400
    home.on.clear()
    home.run(60)
    assert stove.power == 0


def test_sauna_starts_as_a_plate_goes_off():
    """A known appliance is found also when a plate of the cooker switches at the same moment."""
    home = Home()
    stove = cooker(home)
    sauna = home.teach("Kiuas", SAUNA)
    home.on.clear()
    home.run(700)
    home.on.append(PLATES[1])
    home.run(60)
    home.on[:] = [SAUNA]
    home.run(60)
    assert sauna.since is not None
    assert stove.power == 0


def test_unknown_load_is_not_taken_for_plates():
    """A load that no plates add up to stays a finding."""
    home = Home()
    stove = cooker(home)
    home.run(700)
    home.use((0.0, 600.0, 0.0), 300)
    assert stove.power == 0
    assert len(home.learner.findings) == 1


def test_unknown_run_is_moved_to_a_known_pump():
    """The runs move, and the pump is known from now on although it starts with another power."""
    home = Home()
    pump = home.teach("Lämpöpumppu", (1033.0, 1033.0, 1033.0))
    home.on.clear()
    home.run(700)
    home.use((880.0, 880.0, 880.0), 1400)
    (other,) = home.learner.findings
    assert home.learner.merge(other, pump)
    assert home.learner.findings == []
    assert len(pump.runs) == 2
    assert pump.runs == sorted(pump.runs)
    for watts in (880.0, 1100.0, 900.0):
        home.on.append((watts, watts, watts))
        home.run(60)
        assert pump.since is not None
        home.on.clear()
        home.run(700)
        assert pump.since is None
    assert home.learner.findings == []
    assert len(pump.runs) == 5
    assert not home.learner.merge(other, pump)


@pytest.mark.parametrize("start", [900.0, 1000.0, 1100.0, 1200.0])
def test_named_pump_is_known_in_other_weather(start):
    """A pump that has been named from its runs is found also when it starts with another power."""
    home = Home()
    for _ in range(3):
        pump_run(home)
        home.run(3600)
    (pump,) = home.learner.findings
    home.learner.name(pump.id, "Lämpöpumppu")
    runs = len(pump.runs)
    for n in range(8):
        w = start * (1 + 0.2 * n / 7)
        home.on[:] = [(w, w, w)]
        home.run(170)
        assert pump.since is not None
    home.on.clear()
    home.run(120)
    assert pump.since is None
    assert len(pump.runs) == runs + 1
    assert home.learner.findings == []


def pump_with_a_helper(home: Home, before: float, after: float) -> None:
    """Run a compressor. On phase 1 a small helper of 220 W goes on and off some seconds before or after it."""
    helper = (220.0, 0.0, 0.0)
    if before:
        home.on = [helper]
        home.run(before)
    for n in range(130):
        home.on = [helper, (810.0 + 1.5 * n, 1070.0 + 1.9 * n, 1000.0 + 1.9 * n)]
        home.run(10)
    if after:
        home.on = [helper]
        home.run(after)
    home.on = []
    home.run(7000)


@pytest.mark.parametrize("before", [0, 10, 20, 40])
@pytest.mark.parametrize("after", [0, 40])
def test_named_pump_is_known_when_its_helper_switches_at_another_moment(before, after):
    """One phase then tells another power than the two others, but it is the same pump."""
    home = Home()
    home.run(60)
    pump = Load((1028.0, 1073.0, 1000.0), name="Lämpöpumppu")
    home.learner.appliances.append(pump)
    for runs in (1, 2, 3):
        pump_with_a_helper(home, before, after)
        assert home.learner.findings == []
        assert len(pump.runs) == runs
        assert 1250 < pump.runs[-1][1] < 1400
    assert pump.drop is not None


def test_running_unknown_load_is_moved_to_a_known_pump():
    """The appliance goes on running and its switch-off is seen."""
    home = Home()
    pump = home.teach("Lämpöpumppu", (1033.0, 1033.0, 1033.0))
    home.on.clear()
    home.run(700)
    home.on = [(850.0, 850.0, 850.0)]
    home.run(60)
    (other,) = home.learner.findings
    since = other.since
    assert home.learner.merge(other, pump)
    assert pump.since == since
    home.run(600)
    home.on = []
    home.run(60)
    assert pump.since is None
    assert len(pump.runs) == 2


WASHER = (0.0, 1980.0, 0.0)


@pytest.fixture
def laundry():
    """A kettle that is taught, and a washing machine like it that has a plug with a meter."""
    home = Home()
    home.plug = 2.0
    home.learner.read = lambda part: home.plug
    kettle = home.teach("Vedenkeitin", KETTLE)
    home.on.remove(KETTLE)
    home.run(120)
    washer = home.learner.gather("Pesukone", {"sensor.plug": None})
    home.run(60)
    assert kettle.since is None and washer.since is None
    return home, kettle, washer


@pytest.mark.parametrize("lag", [-10, 0, 10, 20, 40])
def test_own_meter_tells_two_alike_appliances_apart(laundry, lag):
    """The heater of a washing machine is not taken for a kettle, also when its plug tells a little early or late."""
    home, kettle, washer = laundry
    runs, found = len(kettle.runs), len(home.learner.findings)
    if lag < 0:
        home.plug = 1982.0
        home.run(-lag)
    home.on.append(WASHER)
    home.run(max(lag, 0))
    home.plug = 1982.0
    home.run(90)
    assert kettle.since is None and washer.power == 1982
    # The kettle is still recognised while the machine heats
    home.on.append(KETTLE)
    home.run(120)
    assert kettle.since is not None
    home.on.remove(KETTLE)
    home.run(60)
    assert kettle.since is None and len(kettle.runs) == runs + 1
    home.on.remove(WASHER)
    home.plug = 2.0
    home.run(120)
    assert kettle.since is None and len(kettle.runs) == runs + 1
    assert len(home.learner.findings) == found


def test_own_meter_and_another_appliance_at_the_same_moment(laundry):
    home, kettle, _ = laundry
    home.on += [WASHER, KETTLE]
    home.plug = 1982.0
    home.run(60)
    assert kettle.since is not None
    home.on.remove(WASHER)
    home.plug = 2.0
    home.run(60)
    assert kettle.since is not None


def test_plug_does_not_hide_a_kettle_that_came_first(laundry):
    home, kettle, _ = laundry
    home.on.append(KETTLE)
    home.run(30)
    home.on.append(WASHER)
    home.plug = 1982.0
    home.run(120)
    assert kettle.since is not None


def test_plug_that_goes_silent(laundry):
    home, kettle, washer = laundry
    home.plug = None
    home.on.append(KETTLE)
    home.run(60)
    assert kettle.since is not None and washer.power == 0


def test_appliances_that_ran_in_an_hour():
    """The largest use comes first. What is left in the background or only touched the hour is not told."""
    home = Home()
    kettle = home.teach("Vedenkeitin", KETTLE)
    home.on.clear()
    home.run(120)
    sauna = home.teach("Kiuas", SAUNA)
    home.run(600)
    home.on.clear()
    home.run(120)
    learner = home.learner
    assert learner.ran(START, START + 3600) == [sauna.id, kettle.id]
    assert learner.ran(START, kettle.runs[0][0] + 30) == []
    home.use(KETTLE, 30)
    home.on.append(SAUNA)
    home.run(300)
    assert learner.ran(home.now - 200, home.now) == [sauna.id]  # it is still on
    sauna.muted = True
    assert learner.ran(START, START + 3600) == [kettle.id]


def test_unknown_load_can_be_named_while_it_is_on():
    """An oven is offered after a minute, stays while its thermostat rests and keeps running when named."""
    home, oven = Home(), (1950.0, 0.0, 0.0)
    home.run(60)
    home.on.append(oven)
    home.run(40)
    assert home.learner.strangers(home.now) == []
    home.run(60)
    (stranger,) = home.learner.strangers(home.now)
    assert home.learner.questions(UTC) == []
    home.on.remove(oven)
    home.run(120)
    assert home.learner.strangers(home.now) == [stranger]
    home.on.append(oven)
    home.run(30)
    assert home.learner.strangers(home.now) == [stranger]
    load = home.learner.name(stranger.id, "Uuni")
    assert load and load.since is not None and home.learner.strangers(home.now) == []


def test_strangers_leave_after_the_rest_and_when_the_user_does_not_know_them():
    """Small, forgotten and old loads are not offered."""
    home = Home()
    home.run(60)
    home.use((1950.0, 0.0, 0.0), 300)
    assert len(home.learner.strangers(home.now)) == 1
    home.run(700)
    assert home.learner.strangers(home.now) == []
    home.on.append((1950.0, 0.0, 0.0))
    home.run(120)
    home.learner.strangers(home.now)[0].hidden = True
    home.on.append((0.0, 400.0, 0.0))
    home.run(120)
    assert home.learner.strangers(home.now) == []


PLATE = (0.0, 2190.0, 0.0)


def pulse(home: Home, times: int) -> None:
    """Let the thermostat of a plate switch it on and off."""
    for _ in range(times):
        home.on.append(PLATE)
        home.run(40)
        home.on.remove(PLATE)
        home.run(30)


def test_pulses_of_a_plate_are_not_a_kettle():
    """A plate with nearly the power of a kettle switches on again and again. A kettle boils in one go."""
    home = Home()
    kettle = home.teach("Vedenkeitin", KETTLE)
    home.on.remove(KETTLE)
    home.run(600)
    home.use(KETTLE, 180)
    home.run(600)
    watts, kwh, runs = kettle.watts, kettle.kwh, list(kettle.runs)
    pulse(home, 6)
    assert kettle.runs == runs and kettle.watts == watts and kettle.since is None
    assert kettle.kwh == pytest.approx(kwh, abs=0.02)
    (plate,) = home.learner.findings
    assert len(plate.runs) == 6 and plate.watts[1] == pytest.approx(2190, abs=5)
    assert guess(plate, UTC) == "stove"
    # The kettle itself is known in the middle of the cooking and after it
    home.use(KETTLE, 180)
    pulse(home, 4)
    home.run(600)
    home.use(KETTLE, 60)
    home.use(KETTLE, 150)
    assert len(kettle.runs) == len(runs) + 3 and len(plate.runs) == 10


def test_pulses_stored_for_a_kettle_are_moved_at_start():
    """What an older version took for a kettle is corrected when it is read."""
    learner = Learner()
    row = Load(KETTLE, name="Kettle", kwh=1.0, runs=[[START, 180], *([START + 9000 + 70 * n, 40] for n in range(6))])
    coffee = Load((0.0, 1100.0, 0.0), name="Kahvinkeitin", runs=list(row.runs))
    data = {"saved": START + 9999, "appliances": [row.as_dict(), coffee.as_dict()]}
    learner.restore(data, START + 9999)
    kettle, maker = learner.appliances
    assert kettle.runs == [[START, 180]] and kettle.kwh == pytest.approx(1 - 2000 * 240 / 3.6e6)
    assert len(maker.runs) == 7 and len(learner.findings[0].runs) == 6


LEFT = (0.0, 2170.0, 0.0)
LEFT_LOW = (0.0, 1080.0, 0.0)
RIGHT = (0.0, 0.0, 1270.0)
COFFEE = (0.0, 1090.0, 0.0)


def simmer(home: Home, load, times: int, on: float = 30, off: float = 40) -> None:
    """Let a thermostat switch a load on and off."""
    for _ in range(times):
        home.on.append(load)
        home.run(on)
        home.on.remove(load)
        home.run(off)


def kitchen() -> tuple[Home, Load, Load]:
    """Teach a coffee maker and a plate that has half of its power at the lower settings."""
    home = Home()
    coffee = home.teach("Kahvinkeitin", COFFEE)
    home.on.remove(COFFEE)
    home.run(3600)
    plate = home.teach("Hella etu vasen", LEFT)
    home.on.remove(LEFT)
    home.run(3600)
    return home, coffee, plate


def test_plate_at_half_power_is_not_a_coffee_maker():
    """A plate heats with full power first and goes on with half of it."""
    home, coffee, plate = kitchen()
    before, watts = [list(coffee.runs), coffee.kwh], coffee.watts
    home.on.append(RIGHT)
    home.run(60)
    home.on.append(LEFT)
    home.run(210)
    home.on.remove(LEFT)
    home.run(40)
    home.on.append(LEFT_LOW)
    home.run(30)
    assert plate.since is not None and coffee.since is None
    assert plate.power == pytest.approx(1080, abs=5) and plate.watts[1] == pytest.approx(2170, abs=5)
    home.on.remove(LEFT_LOW)
    home.run(40)
    simmer(home, LEFT_LOW, 8)
    assert [coffee.runs, coffee.kwh] == before and coffee.watts == watts
    assert len(plate.runs) == 11
    # Coffee is made in the afternoon: a long heating and short ones after it
    home.run(1800)
    simmer(home, COFFEE, 1, on=240)
    simmer(home, COFFEE, 5)
    home.run(600)
    assert len(coffee.runs) == 7 and len(plate.runs) == 11


def test_plate_goes_to_half_power_without_a_break():
    """One of its two coils goes off while the other stays on."""
    home, coffee, plate = kitchen()
    home.on.append(LEFT)
    home.run(120)
    home.on[:] = [LEFT_LOW]
    home.run(60)
    assert plate.since is not None and plate.power == pytest.approx(1085, abs=10) and coffee.since is None
    home.on.clear()
    home.run(60)
    assert plate.since is None and len(plate.runs) == 2 and plate.low is None


def test_low_setting_from_the_start_is_corrected_to_the_plate():
    """Without the full power the pulses first look like a coffee maker."""
    home, coffee, plate = kitchen()
    runs, kwh, watts = list(coffee.runs), coffee.kwh, coffee.watts
    energy = plate.kwh
    simmer(home, LEFT_LOW, 6)
    assert coffee.runs == runs and coffee.watts == watts and len(plate.runs) == 7
    assert coffee.kwh == pytest.approx(kwh, abs=0.003)
    assert plate.kwh - energy == pytest.approx(1080 * 180 / 3.6e6, abs=0.01)


def test_coffee_right_after_cooking():
    """A long heating is the coffee maker even when the plate has just been switched off."""
    home, coffee, plate = kitchen()
    home.use(LEFT, 300)
    runs, energy = len(plate.runs), plate.kwh
    home.on.append(COFFEE)
    home.run(300)
    assert coffee.since is not None and plate.since is None
    home.on.remove(COFFEE)
    home.run(60)
    assert len(plate.runs) == runs and plate.kwh == pytest.approx(energy, abs=0.002)
    assert coffee.runs[-1][1] == pytest.approx(300, abs=20)


def test_half_power_is_stored():
    """A restart in the middle of cooking keeps the level."""
    load = Load(LEFT, name="Liesi", since=START, low=LEFT_LOW)
    again = Load.from_dict(load.as_dict())
    assert again.low == LEFT_LOW and again.power == 1080


@pytest.mark.parametrize("seed", range(20))
def test_two_plates_that_pulse_on_different_phases(seed):
    """The thermostats of two plates switch at the same moment or during each other's steps."""
    home, coffee, left = kitchen()
    dryer = home.teach("Hiustenkuivaaja", (0.0, 0.0, 1245.0))
    home.on.clear()
    home.run(3600)
    right = home.teach("Hella etu oikea", RIGHT)
    home.on.clear()
    home.run(3600)
    before = [list(coffee.runs), list(dryer.runs)]
    home.on = [LEFT, RIGHT]
    home.run(200)
    chance = Random(seed)
    states, ends = [True, True], [home.now, home.now + 20]
    seconds = wrong = 0
    for _ in range(90):
        for n in (0, 1):
            if home.now >= ends[n]:
                states[n] = not states[n]
                ends[n] = home.now + chance.choice([30, 40, 50] if states[n] else [20, 30])
        home.on = [load for load, on in zip((LEFT_LOW, RIGHT), states, strict=True) if on]
        home.run(10)
        seconds += 10
        shown = (left.since is not None, right.since is not None)
        wrong += sum(a != b for a, b in zip(shown, states, strict=True)) * 5
    home.on = []
    home.run(300)
    assert [coffee.runs, dryer.runs] == before
    assert left.since is None and right.since is None
    assert wrong / seconds < 0.4  # every change is seen one reading late


@pytest.mark.parametrize(("rear", "low"), [((0.0, 1230.0, 0.0), 1100.0), ((0.0, 1180.0, 0.0), 1050.0)])
def test_half_power_of_one_plate_near_the_full_power_of_another(rear, low):
    """The nearest plate is chosen, and both keep their runs."""
    home, coffee, front = kitchen()
    back = home.teach("Hella vasen taka", rear)
    home.on.clear()
    home.run(3600)
    runs = [len(load.runs) for load in (coffee, front, back)]
    simmer(home, LEFT, 1, on=200)
    simmer(home, (0.0, low, 0.0), 5)
    simmer(home, rear, 1, on=200)
    simmer(home, rear, 3)
    home.run(300)
    assert [len(load.runs) for load in (coffee, front, back)] == [runs[0], runs[1] + 6, runs[2] + 4]


@pytest.mark.parametrize("between", [0, 10])
def test_pump_starts_as_a_plate_goes_off(between):
    """A plate that was taught alone is told apart from a pump that switches at the same moment."""
    home, coffee, front = kitchen()
    pump = home.teach("Lämpöpumppu", (1090.0, 1290.0, 1210.0))
    home.on.clear()
    home.run(3600)
    back = home.teach("Hella vasen taka", (0.0, 1233.0, 0.0))
    home.on.clear()
    home.run(3600)
    home.on.append((0.0, 1233.0, 0.0))
    home.run(60)
    assert back.since is not None
    start = (1060.0, 1110.0, 1025.0)
    if between:
        home.on.append((600.0, 630.0, 580.0))
        home.run(between)
        home.on.pop()
    home.on[:] = [start]
    home.run(60)
    assert pump.since is not None and back.since is None and coffee.since is None and front.since is None


def test_first_heat_of_a_plate_is_not_a_hair_dryer():
    """The hair dryer is nearer at first, but the pulses that follow tell that it was the plate."""
    home, _, _ = kitchen()
    dryer = home.teach("Hiustenkuivaaja", (0.0, 0.0, 1240.0))
    home.on.clear()
    home.run(3600)
    right = home.teach("Hella etu oikea", RIGHT)
    home.on.clear()
    home.run(3600)
    before = (list(dryer.runs), dryer.watts, len(right.runs))
    energy = dryer.kwh
    simmer(home, (0.0, 0.0, 1250.0), 1, on=200)
    assert len(dryer.runs) == len(before[0]) + 1
    simmer(home, RIGHT, 4)
    home.run(300)
    assert (dryer.runs, dryer.watts, len(right.runs)) == (before[0], before[1], before[2] + 5)
    assert dryer.kwh == pytest.approx(energy, abs=0.001)
    # Drying hair later is still drying hair
    home.run(1800)
    simmer(home, (0.0, 0.0, 1240.0), 1, on=300)
    home.run(600)
    assert len(dryer.runs) == len(before[0]) + 1


def test_plate_starts_beside_another_one():
    """A step between a plate and a hair dryer is the plate while the stove is in use."""
    home, _, left = kitchen()
    dryer = home.teach("Hiustenkuivaaja", (0.0, 0.0, 1238.0))
    home.on.clear()
    home.run(3600)
    right = home.teach("Hella etu oikea", (0.0, 0.0, 1275.0))
    home.on.clear()
    home.run(3600)
    home.on[:] = [LEFT, (0.0, 0.0, 1255.0)]
    home.run(60)
    assert left.since is not None and right.since is not None and dryer.since is None
    home.on.clear()
    home.run(1800)
    home.on[:] = [(0.0, 0.0, 1240.0)]
    home.run(60)
    assert dryer.since is not None and right.since is None


def test_plates_that_change_places_without_a_step():
    """Half of one plate goes off as another with almost the same power goes on."""
    home, coffee, front = kitchen()
    back = home.teach("Hella vasen taka", (0.0, 1233.0, 0.0))
    home.on.clear()
    home.run(3600)
    simmer(home, LEFT, 1, on=200)
    simmer(home, (0.0, 1233.0, 0.0), 1, on=60, off=20)
    home.on[:] = [LEFT_LOW]
    home.run(40)
    home.on[:] = [(0.0, 1233.0, 0.0)]
    home.run(30)
    home.on.append(LEFT_LOW)
    home.run(30)
    assert front.since is not None and back.since is not None and coffee.since is None
    home.on.clear()
    home.run(60)
    assert front.since is None and back.since is None


def test_two_plates_that_looked_like_one():
    """Half of one plate and another plate together look like the first at full power, until the other goes off."""
    home, coffee, front = kitchen()
    home.teach("Hella vasen taka", (0.0, 1233.0, 0.0))
    home.on.clear()
    home.run(3600)
    runs = list(coffee.runs)
    home.on[:] = [LEFT_LOW, (0.0, 1233.0, 0.0)]
    home.run(40)
    home.on[:] = [LEFT_LOW]
    home.run(40)
    assert front.since is not None and front.low is not None and coffee.since is None
    home.on.clear()
    home.run(60)
    assert front.since is None and coffee.runs == runs


@pytest.mark.parametrize(
    ("full", "low"),
    [(2170, 1085), (1800, 900), (2300, 1090), (1500, 1500), (1800, 600), (1650, 1100), (1700, 700), (2200, 1470)],
)
@pytest.mark.parametrize("grouped", [False, True])
def test_stoves_of_different_homes(full, low, grouped):
    """The lower power of a plate may be half of it, a third, two thirds or a smaller zone."""
    home = Home()
    coffee = home.teach("Kahvinkeitin", COFFEE)
    home.on.clear()
    home.run(3600)
    stove = home.teach("Liesi", (0.0, float(full), 0.0))
    home.on.clear()
    home.run(3600)
    if grouped:
        other = home.teach("Toinen levy", RIGHT)
        home.on.clear()
        home.run(3600)
        assert home.learner.join(other, stove)
    before, watts = (list(coffee.runs), pytest.approx(coffee.kwh, abs=0.001)), coffee.watts
    for _ in range(2):  # the second time the power is known from the start
        energy = stove.kwh
        simmer(home, (0.0, float(full), 0.0), 1, on=180)
        simmer(home, (0.0, float(low), 0.0), 10)
        home.run(1200)
        assert (coffee.runs, coffee.kwh) == before and coffee.watts == watts
        assert not home.learner.findings
        assert stove.kwh - energy == pytest.approx((full * 180 + low * 300) / 3.6e6, rel=0.05)
    again = Load.from_dict(stove.as_dict())
    assert again.leaves[0].levels == [tuple(round(w, 1) for w in level) for level in stove.leaves[0].levels]
    # Coffee is still coffee
    simmer(home, COFFEE, 1, on=240)
    simmer(home, COFFEE, 4)
    home.run(600)
    assert len(coffee.runs) == len(before[0]) + 5


def test_unknown_load_that_pulses_by_itself_is_not_a_plate():
    """It has run without the stove before, so it is not a lower power of a plate."""
    home, _, plate = kitchen()
    other = (0.0, 700.0, 0.0)
    simmer(home, other, 5)
    home.run(3600)
    runs = len(plate.runs)
    simmer(home, LEFT, 1, on=180)
    simmer(home, other, 5)
    home.run(600)
    assert len(plate.runs) == runs + 1 and not plate.levels
    assert [len(finding.runs) for finding in home.learner.findings] == [10]


def cooking_home() -> tuple[Home, Load, Load, dict[str, Load]]:
    """A stove with parts beside a coffee maker and a kettle."""
    home = Home()
    loads = {}
    for name, watts in {
        "Kahvinkeitin": COFFEE,
        "Vedenkeitin": (0.0, 2100.0, 0.0),
        "Hella": LEFT,
        "Oikea": RIGHT,
        "Taka": (0.0, 1230.0, 0.0),
    }.items():
        loads[name] = home.teach(name, watts)
        home.on.clear()
        home.run(3600)
    stove = loads["Hella"]
    assert home.learner.join(loads["Oikea"], stove) and home.learner.join(loads["Taka"], stove)
    plates = dict(zip(("front", "right", "rear"), stove.parts, strict=True))
    return home, stove, loads["Kahvinkeitin"], {**plates, "kettle": loads["Vedenkeitin"]}


def test_lowest_setting_is_on_for_one_reading_at_a_time():
    """Such short heatings are counted while cooking goes on, and the stove shows as running."""
    home, stove, coffee, others = cooking_home()
    simmer(home, LEFT, 1, on=180)
    energy, runs = stove.kwh, [len(coffee.runs), len(others["kettle"].runs)]
    for watts in (2150.0, 1400.0, 2170.0, 1900.0, 2170.0):
        home.on.append((0.0, watts, 0.0))
        home.run(10)
        home.on.clear()
        home.run(50)
        assert stove.since is not None
    assert stove.kwh - energy == pytest.approx(9790 * 10 / 3.6e6, rel=0.02)
    assert [len(coffee.runs), len(others["kettle"].runs)] == runs and not home.learner.findings
    home.run(700)
    assert stove.since is None


def test_one_reading_without_cooking_is_not_a_plate():
    """Nothing tells that the stove is in use."""
    home, stove, _, _ = cooking_home()
    energy = stove.kwh
    simmer(home, LEFT, 4, on=10, off=50)
    assert stove.since is None and stove.kwh == energy


def test_plates_on_for_three_readings_that_do_not_settle():
    """One phase is still changing when another plate goes off already."""
    home, stove, _, _ = cooking_home()
    simmer(home, LEFT, 1, on=180)
    energy = stove.kwh
    for _ in range(4):
        home.on[:] = [(0.0, 3230.0, 570.0)]
        home.run(10)
        home.on[:] = [(0.0, 3180.0, 1270.0)]
        home.run(10)
        home.on[:] = [(0.0, 1180.0, 1270.0)]
        home.run(10)
        home.on.clear()
        home.run(30)
    assert stove.kwh - energy == pytest.approx(4 * 10700 * 10 / 3.6e6, rel=0.1)


def test_plate_that_looked_like_half_of_another_is_not_a_kettle():
    """The first plate goes off as the rear one goes on, and comes back while that is still on."""
    home, _, coffee, others = cooking_home()
    runs = [len(coffee.runs), len(others["kettle"].runs)]
    home.on[:] = [LEFT]
    home.run(60)
    home.on[:] = [(0.0, 1130.0, 0.0)]
    home.run(30)
    home.on[:] = [(0.0, 1130.0, 0.0), (0.0, 2100.0, 0.0)]
    home.run(30)
    assert others["front"].since is not None and others["rear"].since is not None
    assert others["kettle"].since is None and coffee.since is None
    home.on.clear()
    home.run(60)
    assert [len(coffee.runs), len(others["kettle"].runs)] == runs


def test_steady_plate_after_cooking_is_not_a_coffee_maker():
    """A plate that was just in use heats steadily at full power, a little less than when it was taught."""
    home, stove, coffee, others = cooking_home()
    simmer(home, LEFT, 1, on=180)
    simmer(home, (0.0, 1230.0, 0.0), 2, on=60)
    simmer(home, LEFT, 1, on=60)
    runs, energy, cups = len(coffee.runs), stove.kwh, coffee.kwh
    home.on[:] = [(0.0, 1130.0, 0.0)]
    home.run(400)
    assert others["rear"].since is not None and others["front"].since is None and coffee.since is None
    home.on.clear()
    home.run(60)
    assert len(coffee.runs) == runs and coffee.kwh == cups
    assert stove.kwh - energy == pytest.approx(1130 * 400 / 3.6e6, rel=0.12)
    # Coffee without cooking is coffee
    home.run(1800)
    simmer(home, COFFEE, 1, on=240)
    assert len(coffee.runs) == runs + 1


@pytest.mark.parametrize("pump_starts", [True, False])
@pytest.mark.parametrize("plate_goes_on", [True, False])
@pytest.mark.parametrize("share", [1.0, 0.5])
def test_heat_pump_and_a_plate_switch_at_the_same_moment(pump_starts, plate_goes_on, share):
    """Two phases tell of the pump, and what is left on the third is the plate."""
    pump, plate = (1000.0, 1060.0, 1040.0), (0.0, 2100.0, 0.0)
    heat = tuple(share * watts for watts in plate)
    home = Home()
    heater = Load(pump, name="Lämpöpumppu", seen=3)
    front, rear = Load(plate, seen=3), Load((0.0, 0.0, 1070.0), seen=3)
    stove = Load((0.0, 0.0, 0.0), name="Liesi", parts=[front, rear])
    home.learner.appliances = [heater, stove]
    home.run(60)
    # The plate has been in use, so its lower power is familiar too
    home.on.append(plate)
    home.run(60)
    home.on.remove(plate)
    home.run(40)
    if not pump_starts:
        home.on.append(pump)
        home.run(40)
    if not plate_goes_on:
        home.on.append(heat)
        home.run(40)
        assert front.since is not None

    (home.on.append if pump_starts else home.on.remove)(pump)
    (home.on.append if plate_goes_on else home.on.remove)(heat)
    home.run(40)
    assert (heater.since is not None) is pump_starts
    assert (front.since is not None) is plate_goes_on
    assert rear.since is None
    assert home.learner.findings == []


def test_small_change_on_another_phase_when_an_appliance_settles():
    """The first phase rises a little just when the kettle is recognised. The readings after it still count."""
    learner = Learner()
    kettle = Load((0.0, 2000.0, 0.0), name="Vedenkeitin", seen=3)
    learner.appliances = [kettle]
    rows = [(400.0, 300.0, 300.0)] * 4 + [(400.0, 2300.0, 300.0)] + [(530.0, 2300.0, 300.0)] * 4
    for n, watts in enumerate([*rows, *[(530.0, 300.0, 300.0)] * 3]):
        learner.add(START + 10 * n, watts, True)
        if n == len(rows) - 1:
            assert kettle.since is not None
    assert kettle.since is None and len(kettle.runs) == 1


@pytest.mark.parametrize(("watts", "seen"), [(250.0, False), (350.0, True)])
def test_smallest_appliance_that_can_be_taught(watts, seen):
    """The card and the README tell the limit of about 300 watts on one phase."""
    home = Home()
    home.run(60)
    home.learner.teach("Pieni", home.now)
    home.on.append((watts, 0.0, 0.0))
    home.run(60)
    assert (home.learner.confirm() is not None) is seen


def alike(parts: bool) -> tuple[Home, Load, Load]:
    """Teach a kettle and a stove that look the same, and take the stove for the kettle."""
    home = Home()
    kettle = home.teach("Vedenkeitin", KETTLE)
    home.on.clear()
    home.run(3600)
    plate = (0.0, 2100.0, 0.0)
    if parts:
        home.learner.teach("Hella", home.now, parts=True)
        home.use((1200.0, 0.0, 0.0), 40)
        home.use(plate, 40)
        stove = home.learner.confirm()
    else:
        stove = home.teach("Hella", plate)
        home.on.clear()
    assert stove
    home.run(3600)
    home.on.append(KETTLE)
    home.run(600)
    assert kettle.since is not None and stove.since is None
    return home, kettle, stove


@pytest.mark.parametrize("parts", [False, True])
def test_run_is_changed_to_the_suggested_appliance(parts):
    """The run and its energy move, earlier ones stay, and the switch-off is that of the new one."""
    home, kettle, stove = alike(parts)
    assert home.learner.mixed(kettle) == "Hella"
    since, run, before, runs = kettle.since, kettle.run, (kettle.kwh, stove.kwh), list(kettle.runs)
    assert run > 0.3
    assert home.learner.swap(kettle, stove)
    assert kettle.since is None and kettle.runs == runs
    assert stove.since == since and stove.run == pytest.approx(run)
    assert (kettle.kwh, stove.kwh) == pytest.approx((before[0] - run, before[1] + run))
    assert [leaf.watts[1] > 1500 for leaf in stove.leaves if leaf.since is not None] == [True]
    home.run(600)
    assert kettle.since is None and stove.since == since
    home.on.clear()
    home.run(PAUSE + 60)
    assert stove.since is None and stove.runs[-1][0] == since and kettle.runs == runs


def test_run_is_changed_only_to_what_is_suggested():
    """Nothing is offered for an idle appliance, without a look-alike or when that one is already on."""
    home, kettle, stove = alike(False)
    sauna = Load(SAUNA, name="Kiuas")
    home.learner.appliances.append(sauna)
    assert not home.learner.swap(kettle, sauna)
    stove.since = home.now
    assert home.learner.swap_to(kettle) is None
    stove.since = None
    assert home.learner.swap_to(kettle) == (stove, stove)
    home.learner.wrong(kettle)
    assert home.learner.swap_to(kettle) is None
    home.learner.appliances.remove(stove)
    kettle.since = home.now
    assert home.learner.swap_to(kettle) is None and not home.learner.swap(kettle, stove)


def test_energy_of_a_run():
    """A run counts from its start, stays after it, and begins again. Standby power is only in the day."""
    learner, now = Learner(), 1_000_000.0
    watts = {"sensor.tv": 1000.0}
    learner.read = lambda part: watts[part.entity]
    tv = learner.gather("TV", {"sensor.tv": None})

    def run(seconds):
        nonlocal now
        for _ in range(seconds // 10):
            now += 10
            learner.add(now, (0.0, 0.0, 0.0), False)

    run(3610)
    assert tv.spent(now) == pytest.approx(1.0, abs=0.01)
    watts["sensor.tv"] = 2.0
    run(3600)
    assert tv.since is None
    assert tv.spent(now) == pytest.approx(1.0, abs=0.01)
    used, tv.dawn = tv.spent(now), 0.5
    assert tv.today == pytest.approx(tv.kwh - 0.5)
    again = Load.from_dict(tv.as_dict())
    assert (again.spent(now), again.dawn) == (pytest.approx(used, abs=0.001), 0.5)
    watts["sensor.tv"] = 1000.0
    run(1810)
    assert tv.spent(now) == pytest.approx(0.5, abs=0.01)
    assert tv.today > 1


def test_energy_of_a_run_that_was_not_counted():
    """It is the usual power over the run. Parts have no usual power, so nothing is told."""
    load = Load((0.0, 2000.0, 0.0), runs=[[1000.0, 1800.0]])
    assert load.spent(5000.0) == pytest.approx(1.0)
    load.since = 5000.0
    assert load.spent(6800.0) == pytest.approx(1.0)
    load.split()
    assert load.spent(6800.0) is None
    assert Load((0.0, 2000.0, 0.0)).spent(0.0) is None


def test_older_storage_begins_a_new_run_of_what_is_always_on():
    """The older version did not count the run, which might never end."""
    learner = Learner()
    learner.read = lambda part: 40.0
    fan = learner.gather("Fan", {"sensor.fan": None})
    for now in range(1000, 1100, 10):
        learner.add(float(now), (0.0, 0.0, 0.0), False)
    assert fan.since is not None
    data = learner.as_dict()
    for key in ("used", "dawn"):
        del data["appliances"][0][key]
    again = Learner()
    again.read = learner.read
    again.restore(data, 1100.0)
    (fan,) = again.appliances
    assert (fan.since, fan.today, len(fan.runs)) == (None, None, 1)
    again.add(1100.0, (0.0, 0.0, 0.0), False)
    assert (fan.since, fan.spent(1100.0)) == (1100.0, 0.0)
