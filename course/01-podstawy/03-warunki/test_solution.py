import pytest

from solution import grade, ticket_price, years_label


@pytest.mark.parametrize(
    ("points", "expected"),
    [
        (0, 2.0),
        (49, 2.0),
        (49.9, 2.0),  # tuż pod progiem
        (50, 3.0),  # dokładnie na progu
        (59, 3.0),
        (60, 3.5),
        (69.5, 3.5),
        (70, 4.0),
        (79.5, 4.0),
        (80, 4.5),
        (89, 4.5),
        (90, 5.0),
        (100, 5.0),
    ],
)
def test_grade(points, expected):
    result = grade(points)
    assert result == expected, f"grade({points}) powinno zwrócić {expected}, a zwróciło {result!r}"


@pytest.mark.parametrize("points", [-1, 100.5, 101])
def test_grade_rejects_out_of_range(points):
    with pytest.raises(ValueError):
        grade(points)


@pytest.mark.parametrize("points", ["80", None, True, False])
def test_grade_rejects_non_numbers(points):
    # True i False to w Pythonie też int — trzeba je odrzucić osobno.
    with pytest.raises(TypeError):
        grade(points)


@pytest.mark.parametrize(
    ("years", "expected"),
    [
        (0, "0 lat"),
        (1, "1 rok"),
        (2, "2 lata"),
        (4, "4 lata"),
        (5, "5 lat"),
        (11, "11 lat"),
        (12, "12 lat"),  # 12–14 to wyjątek od reguły 2–4
        (14, "14 lat"),
        (21, "21 lat"),  # tylko samo 1 to „rok”
        (22, "22 lata"),
        (25, "25 lat"),
        (101, "101 lat"),
        (102, "102 lata"),
        (112, "112 lat"),
        (1000, "1000 lat"),
    ],
)
def test_years_label(years, expected):
    result = years_label(years)
    assert result == expected, f"years_label({years}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_years_label_rejects_negative():
    with pytest.raises(ValueError):
        years_label(-1)


@pytest.mark.parametrize("years", [2.0, "2", None, True])
def test_years_label_rejects_non_int(years):
    with pytest.raises(TypeError):
        years_label(years)


@pytest.mark.parametrize(
    ("age", "is_student", "expected"),
    [
        (0, False, 0.0),
        (6, True, 0.0),  # dziecko-uczeń: darmowy bilet jest korzystniejszy niż 50%
        (7, False, 10.0),  # od 7 lat już nie za darmo
        (17, False, 10.0),
        (18, False, 20.0),
        (25, True, 10.0),
        (64, False, 20.0),
        (65, False, 14.0),
        (70, True, 10.0),  # senior-student: 50% jest korzystniejsze niż 30%
    ],
)
def test_ticket_price(age, is_student, expected):
    result = ticket_price(age, is_student)
    assert result == pytest.approx(expected), (
        f"ticket_price({age}, {is_student}) powinno zwrócić {expected}, a zwróciło {result!r}"
    )


def test_ticket_price_rejects_negative_age():
    with pytest.raises(ValueError):
        ticket_price(-1, False)


@pytest.mark.parametrize("age", [None, "30"])
def test_ticket_price_rejects_non_numbers(age):
    with pytest.raises(TypeError):
        ticket_price(age, False)
