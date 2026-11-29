import pytest

from solution import is_valid_pesel, pesel_birth_date, pesel_gender

# Poprawne numery: (PESEL, płeć, data urodzenia) — po jednym z każdego stulecia.
VALID = [
    ("44051401359", "M", "1944-05-14"),
    ("90013145683", "F", "1990-01-31"),
    ("05230312345", "F", "2005-03-03"),  # zaczyna się od zera
    ("99923101275", "M", "1899-12-31"),
    ("01410100007", "F", "2101-01-01"),
    ("99671545611", "M", "2299-07-15"),
]

INVALID = [
    "44051401358",  # zła cyfra kontrolna
    "4405140135",  # 10 cyfr
    "440514013590",  # 12 cyfr
    "4405140135a",  # litera
    "44 51401359",  # spacja zamiast cyfry
    "",  # pusty napis
    "44131401350",  # miesiąc 13 (cyfra kontrolna się zgadza!)
    "44001401354",  # miesiąc 00
    "44931401354",  # miesiąc 93 — poza zakresem 1800–1899 (81–92)
    "44053201353",  # dzień 32
    "44050001352",  # dzień 00
]


@pytest.mark.parametrize("pesel", [p for p, _, _ in VALID])
def test_is_valid_pesel_accepts_valid_numbers(pesel):
    assert is_valid_pesel(pesel) is True, f"{pesel} to poprawny PESEL"


@pytest.mark.parametrize("pesel", INVALID)
def test_is_valid_pesel_rejects_invalid_numbers(pesel):
    assert is_valid_pesel(pesel) is False, f"{pesel!r} nie jest poprawnym PESEL-em"


@pytest.mark.parametrize("pesel", [44051401359, None])
def test_is_valid_pesel_rejects_non_text(pesel):
    # Liczba zgubiłaby wiodące zero, dlatego wymagamy napisu.
    with pytest.raises(TypeError):
        is_valid_pesel(pesel)


@pytest.mark.parametrize(("pesel", "gender"), [(p, g) for p, g, _ in VALID])
def test_pesel_gender(pesel, gender):
    result = pesel_gender(pesel)
    assert result == gender, f"pesel_gender({pesel!r}) powinno zwrócić {gender!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(("pesel", "birth_date"), [(p, d) for p, _, d in VALID])
def test_pesel_birth_date(pesel, birth_date):
    result = pesel_birth_date(pesel)
    assert result == birth_date, (
        f"pesel_birth_date({pesel!r}) powinno zwrócić {birth_date!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("pesel", ["44051401358", "44131401350", ""])
def test_gender_and_birth_date_reject_invalid_numbers(pesel):
    with pytest.raises(ValueError):
        pesel_gender(pesel)
    with pytest.raises(ValueError):
        pesel_birth_date(pesel)


@pytest.mark.parametrize("pesel", [44051401359, None])
def test_gender_and_birth_date_reject_non_text(pesel):
    with pytest.raises(TypeError):
        pesel_gender(pesel)
    with pytest.raises(TypeError):
        pesel_birth_date(pesel)
