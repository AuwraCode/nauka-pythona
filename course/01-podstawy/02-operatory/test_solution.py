import pytest

from solution import clamp, format_duration, is_leap_year, split_bill


@pytest.mark.parametrize(
    ("year", "expected"),
    [
        (2024, True),
        (2023, False),
        (1900, False),  # podzielny przez 100, ale nie przez 400
        (2000, True),  # podzielny przez 400
        (2100, False),
        (2400, True),
        (4, True),
        (1, False),
    ],
)
def test_is_leap_year(year, expected):
    result = is_leap_year(year)
    assert result is expected, f"is_leap_year({year}) powinno zwrócić {expected}, a zwróciło {result!r}"


@pytest.mark.parametrize("year", [2024.0, "2024", None])
def test_is_leap_year_rejects_non_int(year):
    with pytest.raises(TypeError):
        is_leap_year(year)


@pytest.mark.parametrize(
    ("seconds", "expected"),
    [
        (0, "0:00:00"),
        (59, "0:00:59"),
        (60, "0:01:00"),
        (3599, "0:59:59"),
        (3600, "1:00:00"),
        (3725, "1:02:05"),
        (86399, "23:59:59"),
        (90000, "25:00:00"),  # godziny nie mają limitu
    ],
)
def test_format_duration(seconds, expected):
    result = format_duration(seconds)
    assert result == expected, (
        f"format_duration({seconds}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_format_duration_rejects_negative():
    with pytest.raises(ValueError):
        format_duration(-1)


@pytest.mark.parametrize("seconds", [3725.0, "60", None])
def test_format_duration_rejects_non_int(seconds):
    with pytest.raises(TypeError):
        format_duration(seconds)


@pytest.mark.parametrize(
    ("total", "people", "expected"),
    [
        (100, 3, 33.33),
        (100, 4, 25.0),
        (10, 3, 3.33),
        (250, 6, 41.67),
        (99.99, 1, 99.99),
        (0, 5, 0.0),  # pusty rachunek
    ],
)
def test_split_bill(total, people, expected):
    result = split_bill(total, people)
    assert result == pytest.approx(expected), (
        f"split_bill({total}, {people}) powinno zwrócić {expected}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(("total", "people"), [(100, 0), (100, -2), (-10, 2)])
def test_split_bill_rejects_invalid_values(total, people):
    # Także dla people == 0 oczekujemy ValueError, a nie ZeroDivisionError.
    with pytest.raises(ValueError):
        split_bill(total, people)


@pytest.mark.parametrize(("total", "people"), [(100, None), ("100", 2)])
def test_split_bill_rejects_wrong_types(total, people):
    with pytest.raises(TypeError):
        split_bill(total, people)


@pytest.mark.parametrize(
    ("value", "low", "high", "expected"),
    [
        (15, 0, 10, 10),
        (-3, 0, 10, 0),
        (5, 0, 10, 5),
        (0, 0, 10, 0),  # wartości na granicach się nie zmieniają
        (10, 0, 10, 10),
        (2.5, 1.5, 3.5, 2.5),
        (7, 7, 7, 7),  # przedział jednopunktowy
    ],
)
def test_clamp(value, low, high, expected):
    result = clamp(value, low, high)
    assert result == expected, f"clamp({value}, {low}, {high}) powinno zwrócić {expected}, a zwróciło {result!r}"


def test_clamp_rejects_reversed_range():
    with pytest.raises(ValueError):
        clamp(5, 10, 0)


@pytest.mark.parametrize("value", [None, "5"])
def test_clamp_rejects_non_numbers(value):
    with pytest.raises(TypeError):
        clamp(value, 0, 10)
