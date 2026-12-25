"""Recognising appliances: jumps, teaching, questions and corrections."""

from datetime import UTC, datetime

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
    home.learner.add(home.now + 20, (900.0, 900.0, 900.0), whole=True)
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
