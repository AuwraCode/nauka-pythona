# Rozwiązanie wzorcowe — polowanie na przypadki brzegowe.
# Komentarz przy każdym wierszu mówi, jaki błąd ten przypadek mógłby wyłapać.
import pytest

from target import format_thousands, initials


@pytest.mark.parametrize(
    ("n", "expected"),
    [
        (1234567, "1 234 567"),  # typowy przypadek
        (0, "0"),  # zero — pętla „dopóki n > 0” nie wykona się ani razu
        (7, "7"),  # jedna cyfra
        (999, "999"),  # największa liczba bez spacji
        (1000, "1 000"),  # pierwsza ze spacją — granica
        (1050, "1 050"),  # grupa zaczynająca się od zera
        (1000005, "1 000 005"),  # cała grupa zer w środku
        (-1234, "-1 234"),  # ujemna z niepełną pierwszą grupą
        (-123456, "-123 456"),  # ujemna z pełnymi grupami — minus nie dostaje własnej grupy
        (-1000, "-1 000"),  # ujemna granica
        (10**18 + 1, "1 000 000 000 000 000 001"),  # ogromna — float zgubiłby ostatnią cyfrę
        (12345678901234567890, "12 345 678 901 234 567 890"),  # ogromna, każda cyfra inna
    ],
)
def test_format_thousands(n, expected):
    assert format_thousands(n) == expected


@pytest.mark.parametrize("n", [True, False, 12.5, 1000.0, "1000", None])
def test_format_thousands_rejects_non_integers(n):
    # True i False to dla Pythona też int — specyfikacja każe je odrzucić
    with pytest.raises(TypeError):
        format_thousands(n)


@pytest.mark.parametrize(
    ("full_name", "expected"),
    [
        ("Jan Kowalski", "JK"),  # typowy przypadek
        ("jan kowalski", "JK"),  # małe litery
        ("Cher", "C"),  # jedno słowo
        ("Anna Maria Nowak", "AMN"),  # więcej niż dwa słowa
        ("  Jan   Kowalski  ", "JK"),  # nadmiarowe spacje na brzegach i w środku
        ("Jan\tKowalski", "JK"),  # tabulator zamiast spacji
        ("Maria Skłodowska-Curie", "MSC"),  # łącznik rozdziela słowa
        ("łukasz żak", "ŁŻ"),  # polskie litery na początku słów
        ("", ""),  # pusty napis
        ("   ", ""),  # same spacje
    ],
)
def test_initials(full_name, expected):
    assert initials(full_name) == expected


@pytest.mark.parametrize("full_name", [None, 42, ["Jan", "Kowalski"]])
def test_initials_rejects_non_text(full_name):
    with pytest.raises(TypeError):
        initials(full_name)
