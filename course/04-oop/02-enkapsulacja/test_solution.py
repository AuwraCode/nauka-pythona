import pytest

from solution import Thermostat


@pytest.mark.parametrize("celsius", [20, 5, 30, 22.5])  # 5 i 30 to dozwolone granice
def test_initial_temperature(celsius):
    result = Thermostat(celsius).celsius
    assert result == celsius, f"Thermostat({celsius!r}).celsius powinno zwrócić {celsius!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("celsius", [4.9, 30.1, -10, 100])
def test_initial_temperature_out_of_range_raises_value_error(celsius):
    with pytest.raises(ValueError):
        Thermostat(celsius)


@pytest.mark.parametrize("celsius", ["20", None, True, [20]])
def test_initial_temperature_wrong_type_raises_type_error(celsius):
    with pytest.raises(TypeError):
        Thermostat(celsius)


@pytest.mark.parametrize("new_value", [25, 5, 30, 18.5])
def test_celsius_setter_changes_temperature(new_value):
    thermostat = Thermostat(20)
    thermostat.celsius = new_value
    result = thermostat.celsius
    call = f"t = Thermostat(20); t.celsius = {new_value!r}; t.celsius"
    assert result == new_value, f"{call} powinno zwrócić {new_value!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("bad_value", [31, 4, -273])
def test_celsius_setter_out_of_range_keeps_old_value(bad_value):
    thermostat = Thermostat(20)
    with pytest.raises(ValueError):
        thermostat.celsius = bad_value
    setup = f"t = Thermostat(20); t.celsius = {bad_value!r} → ValueError"
    result = thermostat.celsius
    assert result == 20, f"{setup}; t.celsius powinno zwrócić 20, a zwróciło {result!r}"
    result = thermostat.history
    assert result == [20], f"{setup}; t.history powinno zwrócić [20], a zwróciło {result!r}"


@pytest.mark.parametrize("bad_value", ["25", None, False])
def test_celsius_setter_wrong_type_keeps_old_value(bad_value):
    thermostat = Thermostat(20)
    with pytest.raises(TypeError):
        thermostat.celsius = bad_value
    result = thermostat.celsius
    call = f"t = Thermostat(20); t.celsius = {bad_value!r} → TypeError; t.celsius"
    assert result == 20, f"{call} powinno zwrócić 20, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("celsius", "expected"),
    [
        (20, 68.0),
        (5, 41.0),
        (30, 86.0),
        (22.5, 72.5),
        (25, 77.0),
    ],
)
def test_fahrenheit_getter(celsius, expected):
    result = Thermostat(celsius).fahrenheit
    assert result == pytest.approx(expected), (
        f"Thermostat({celsius!r}).fahrenheit powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("fahrenheit", "expected"),
    [
        (68, 20.0),
        (77, 25.0),
        (50, 10.0),
        (71.6, 22.0),
    ],
)
def test_fahrenheit_setter_converts_to_celsius(fahrenheit, expected):
    thermostat = Thermostat(20)
    thermostat.fahrenheit = fahrenheit
    result = thermostat.celsius
    call = f"t = Thermostat(20); t.fahrenheit = {fahrenheit!r}; t.celsius"
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("fahrenheit", [212, 32, 100])  # 100 °C, 0 °C i ok. 37,8 °C
def test_fahrenheit_setter_validates_range(fahrenheit):
    thermostat = Thermostat(20)
    with pytest.raises(ValueError):
        thermostat.fahrenheit = fahrenheit
    result = thermostat.celsius
    call = f"t = Thermostat(20); t.fahrenheit = {fahrenheit!r} → ValueError; t.celsius"
    assert result == 20, f"{call} powinno zwrócić 20, a zwróciło {result!r}"


@pytest.mark.parametrize("fahrenheit", ["70", None])
def test_fahrenheit_setter_rejects_wrong_type(fahrenheit):
    thermostat = Thermostat(20)
    with pytest.raises(TypeError):
        thermostat.fahrenheit = fahrenheit


def test_new_thermostat_history_has_initial_value():
    result = Thermostat(21).history
    assert result == [21], f"Thermostat(21).history powinno zwrócić [21], a zwróciło {result!r}"


def test_history_records_only_successful_settings():
    thermostat = Thermostat(20)
    thermostat.celsius = 22
    thermostat.fahrenheit = 77
    with pytest.raises(ValueError):
        thermostat.celsius = 40  # nieudane ustawienie nie trafia do historii
    result = thermostat.history
    expected = [20, 22, 25.0]
    call = "t = Thermostat(20); t.celsius = 22; t.fahrenheit = 77; t.celsius = 40 → ValueError; t.history"
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_history_returns_a_copy():
    thermostat = Thermostat(20)
    copy = thermostat.history
    copy.append(99)
    result = thermostat.history
    call = "t = Thermostat(20); h = t.history; h.append(99); t.history"
    assert result == [20], f"{call} powinno zwrócić [20], a zwróciło {result!r}"


def test_history_is_read_only():
    thermostat = Thermostat(20)
    with pytest.raises(AttributeError):
        thermostat.history = []


def test_thermostats_have_separate_histories():
    first = Thermostat(20)
    second = Thermostat(25)
    first.celsius = 22
    result = second.history
    call = "a = Thermostat(20); b = Thermostat(25); a.celsius = 22; b.history"
    assert result == [25], f"{call} powinno zwrócić [25], a zwróciło {result!r}"
