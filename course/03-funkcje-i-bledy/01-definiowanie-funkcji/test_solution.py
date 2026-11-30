import pytest

from solution import convert, from_celsius, temperature_summary, to_celsius


@pytest.mark.parametrize(
    ("func", "expected"),
    [
        pytest.param(to_celsius, {"value": float, "unit": str, "return": float}, id="to_celsius"),
        pytest.param(from_celsius, {"celsius": float, "unit": str, "return": float}, id="from_celsius"),
        pytest.param(
            convert, {"value": float, "from_unit": str, "to_unit": str, "return": float}, id="convert"
        ),
        pytest.param(
            temperature_summary,
            {"readings": list[float], "return": tuple[float, float, float]},
            id="temperature_summary",
        ),
    ],
)
def test_type_hints(func, expected):
    result = func.__annotations__
    assert result == expected, (
        f"{func.__name__}.__annotations__ powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("value", "unit", "expected"),
    [
        (100, "C", 100.0),
        (20.5, "C", 20.5),
        (212, "F", 100.0),  # wrzenie wody
        (32, "F", 0.0),  # zamarzanie wody
        (-40, "F", -40.0),  # w tym punkcie obie skale się spotykają
        (98.6, "F", 37.0),
        (300, "K", 26.85),
        (0, "K", -273.15),  # dokładnie zero absolutne — jeszcze poprawne
        (-273.15, "C", -273.15),
    ],
)
def test_to_celsius(value, unit, expected):
    result = to_celsius(value, unit)
    assert result == pytest.approx(expected), (
        f"to_celsius({value!r}, {unit!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("value", "unit", "expected"),
    [
        (25, "C", 25.0),
        (100, "F", 212.0),
        (0, "F", 32.0),
        (-40, "F", -40.0),
        (37, "F", 98.6),
        (0, "K", 273.15),
        (-273.15, "K", 0.0),  # zero absolutne to 0 K
    ],
)
def test_from_celsius(value, unit, expected):
    result = from_celsius(value, unit)
    assert result == pytest.approx(expected), (
        f"from_celsius({value!r}, {unit!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("value", "from_unit", "to_unit", "expected"),
    [
        (212, "F", "K", 373.15),
        (373.15, "K", "F", 212.0),
        (0, "K", "F", -459.67),
        (-40, "C", "F", -40.0),
        (98.6, "F", "C", 37.0),
        (300, "K", "C", 26.85),
        (20, "C", "C", 20.0),  # ta sama jednostka — wartość bez zmian
    ],
)
def test_convert(value, from_unit, to_unit, expected):
    result = convert(value, from_unit, to_unit)
    assert result == pytest.approx(expected), (
        f"convert({value!r}, {from_unit!r}, {to_unit!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("func", [to_celsius, from_celsius], ids=["to_celsius", "from_celsius"])
@pytest.mark.parametrize("value", ["100", None, True, [100]])
def test_conversions_reject_non_numbers(func, value):
    with pytest.raises(TypeError):
        func(value, "C")


@pytest.mark.parametrize("func", [to_celsius, from_celsius], ids=["to_celsius", "from_celsius"])
@pytest.mark.parametrize("unit", [None, 5, ["C"]])
def test_conversions_reject_non_text_unit(func, unit):
    with pytest.raises(TypeError):
        func(100, unit)


@pytest.mark.parametrize("func", [to_celsius, from_celsius], ids=["to_celsius", "from_celsius"])
@pytest.mark.parametrize("unit", ["X", "c", "", "Celsius"])
def test_conversions_reject_unknown_unit(func, unit):
    with pytest.raises(ValueError):
        func(100, unit)


@pytest.mark.parametrize(("value", "unit"), [(-300, "C"), (-1, "K"), (-500, "F")])
def test_to_celsius_rejects_below_absolute_zero(value, unit):
    with pytest.raises(ValueError):
        to_celsius(value, unit)


@pytest.mark.parametrize("unit", ["C", "F", "K"])
def test_from_celsius_rejects_below_absolute_zero(unit):
    with pytest.raises(ValueError):
        from_celsius(-274, unit)


@pytest.mark.parametrize(
    ("args", "error"),
    [
        (("100", "C", "F"), TypeError),
        ((100, "C", None), TypeError),
        ((100, "C", "X"), ValueError),
        ((100, "X", "C"), ValueError),
        ((-5, "K", "C"), ValueError),
    ],
)
def test_convert_passes_errors_on(args, error):
    with pytest.raises(error):
        convert(*args)


@pytest.mark.parametrize(
    ("readings", "expected"),
    [
        ([21.5, 18.0, 25.5], (18.0, 25.5, 21.666666666666668)),
        ([20], (20, 20, 20.0)),  # jeden pomiar: najniższy, najwyższy i średnia są równe
        ([-5, 0, 5], (-5, 5, 0.0)),
        ([-3.5, -10.0, -1.5], (-10.0, -1.5, -5.0)),
        ([1, 2, 3, 4], (1, 4, 2.5)),
    ],
)
def test_temperature_summary(readings, expected):
    result = temperature_summary(readings)
    assert isinstance(result, tuple), (
        f"temperature_summary({readings!r}) powinno zwrócić krotkę (tuple), a zwróciło {type(result).__name__}"
    )
    assert result == pytest.approx(expected), (
        f"temperature_summary({readings!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_temperature_summary_rejects_empty_list():
    with pytest.raises(ValueError):
        temperature_summary([])


@pytest.mark.parametrize("readings", [None, "21.5", 21.5])
def test_temperature_summary_rejects_non_list(readings):
    with pytest.raises(TypeError):
        temperature_summary(readings)
