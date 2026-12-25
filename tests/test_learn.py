"""Recognising appliances: jumps, teaching, questions and corrections."""

from datetime import UTC, datetime

from custom_components.sahkotaulu.learn import TEACH_TIME, Learner, Load, guess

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
    home.learner.wrong(sauna, home.now)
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
