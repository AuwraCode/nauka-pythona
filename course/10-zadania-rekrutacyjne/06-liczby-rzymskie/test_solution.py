import pytest

from solution import from_roman, to_roman

# Testy z @pytest.mark.public to jawne przykłady z treści zadania — w Livecodingu można je
# uruchamiać w trakcie. Pozostałe (ukryte) sprawdza dopiero zatwierdzenie.


@pytest.mark.public
@pytest.mark.parametrize(("number", "expected"), [(4, "IV"), (1994, "MCMXCIV"), (2026, "MMXXVI"), (3999, "MMMCMXCIX")])
def test_example_to_roman(number, expected):
    result = to_roman(number)
    assert result == expected, f"to_roman({number!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.public
@pytest.mark.parametrize(("text", "expected"), [("XLII", 42), ("MCMXCIV", 1994)])
def test_example_from_roman(text, expected):
    result = from_roman(text)
    assert result == expected, f"from_roman({text!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("number", "expected"),
    [
        (1, "I"),
        (2, "II"),
        (3, "III"),
        (5, "V"),
        (9, "IX"),
        (14, "XIV"),
        (40, "XL"),
        (49, "XLIX"),  # 40 + 9, a nie „IL”
        (90, "XC"),
        (400, "CD"),
        (444, "CDXLIV"),
        (900, "CM"),
        (1000, "M"),
        (3888, "MMMDCCCLXXXVIII"),  # najdłuższy zapis w zakresie
    ],
)
def test_to_roman(number, expected):
    result = to_roman(number)
    assert result == expected, f"to_roman({number!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("number", [0, -1, 4000, 10**6])
def test_to_roman_rejects_out_of_range(number):
    with pytest.raises(ValueError):
        to_roman(number)


@pytest.mark.parametrize("number", ["12", 4.0, None, True])
def test_to_roman_rejects_non_integers(number):
    with pytest.raises(TypeError):
        to_roman(number)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("I", 1),
        ("III", 3),
        ("IV", 4),
        ("IX", 9),
        ("XIV", 14),
        ("XLIX", 49),
        ("XCIX", 99),
        ("CDXLIV", 444),
        ("MMXXVI", 2026),
        ("MMMCMXCIX", 3999),
        ("MMMDCCCLXXXVIII", 3888),
    ],
)
def test_from_roman(text, expected):
    result = from_roman(text)
    assert result == expected, f"from_roman({text!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    "text",
    [
        "",  # pusty napis
        "ABC",  # nieznane znaki
        "xiv",  # małe litery
        "X V",  # spacja w środku
        " XIV",  # spacja na początku
        "IIII",  # za dużo powtórzeń
        "XXXX",
        "MMMM",
        "VV",  # V, L i D nie mogą się powtarzać
        "LL",
        "DD",
        "IC",  # niedozwolone odejmowanie
        "IM",
        "VX",
        "XM",
        "IXX",  # zła kolejność symboli
        "IIV",
        "XIIII",
    ],
)
def test_from_roman_rejects_invalid_text(text):
    with pytest.raises(ValueError):
        from_roman(text)


@pytest.mark.parametrize("text", [None, 42, ["X"]])
def test_from_roman_rejects_non_text(text):
    with pytest.raises(TypeError):
        from_roman(text)


def test_round_trip_for_all_numbers():
    for number in range(1, 4000):
        roman = to_roman(number)
        result = from_roman(roman)
        assert result == number, f"from_roman({roman!r}) powinno zwrócić {number!r}, a zwróciło {result!r}"
