# Rozwiązanie wzorcowe — sparametryzowane testy slugify.
# Każdy wiersz tabeli to osobny przypadek: jedna reguła z zadania, jeden pomysł na błąd.
import pytest

from target import slugify


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("python", "python"),  # jedno słowo — nie ma czego zmieniać
        ("Ala ma kota", "ala-ma-kota"),  # wielkie litery i pojedyncze spacje
        ("Zażółć gęślą jaźń", "zazolc-gesla-jazn"),  # wszystkie małe polskie litery
        ("ŁÓDŹ", "lodz"),  # wielkie polskie litery, w tym Ł
        ("Python 3", "python-3"),  # cyfry zostają
        ("Ala,  ma kota!", "ala-ma-kota"),  # kilka znaków pod rząd daje jeden separator
        ("  Witaj świecie! ", "witaj-swiecie"),  # bez separatora na początku i na końcu
        ("?!", ""),  # nie zostaje ani jedna litera
    ],
)
def test_slugify(text, expected):
    assert slugify(text) == expected


@pytest.mark.parametrize(
    ("text", "separator", "expected"),
    [
        ("Ala ma kota", "_", "ala_ma_kota"),
        (" Dzień dobry! ", ".", "dzien.dobry"),
    ],
)
def test_slugify_with_custom_separator(text, separator, expected):
    assert slugify(text, separator) == expected
