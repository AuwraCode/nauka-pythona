import pytest

from solution import column_name, column_number


@pytest.mark.parametrize(
    ("number", "expected"),
    [
        (1, "A"),
        (2, "B"),
        (26, "Z"),  # ostatnia nazwa jednoliterowa
        (27, "AA"),  # po Z zaczynają się dwie litery
        (29, "AC"),
        (52, "AZ"),  # Z na końcu, a nie „zero z przeniesieniem”
        (53, "BA"),
        (702, "ZZ"),  # ostatnia nazwa dwuliterowa
        (703, "AAA"),
        (16384, "XFD"),
        (18278, "ZZZ"),
        (1_000_000_000, "CFDGSXL"),  # górna granica z ograniczeń
    ],
)
def test_column_name(number, expected):
    call = f"column_name({number!r})"
    result = column_name(number)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("A", 1),
        ("Z", 26),
        ("AA", 27),
        ("AZ", 52),
        ("BA", 53),
        ("ZZ", 702),
        ("AAA", 703),
        ("XFD", 16384),
        ("ZZZ", 18278),
        ("CFDGSXL", 1_000_000_000),
        ("ZZZZZZZ", 8_353_082_582),  # najdłuższa nazwa z ograniczeń
    ],
)
def test_column_number(name, expected):
    call = f"column_number({name!r})"
    result = column_number(name)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
