import pytest

from solution import closest_word, edit_distance


@pytest.mark.parametrize(
    ("first", "second", "expected"),
    [
        ("kot", "kos", 1),
        ("las", "lasy", 1),
        ("kot", "kto", 2),
        ("sobota", "robot", 2),
        ("", "dom", 3),
        ("", "", 0),
        ("dom", "", 3),
        ("kot", "kot", 0),
        ("lasy", "las", 1),
        ("abc", "xyz", 3),
        ("ab", "ba", 2),
        ("abc", "cab", 2),
        ("aaaa", "aa", 2),
        ("telefon", "elefant", 3),
        ("algorytm", "logarytm", 3),
        ("programowanie", "programista", 6),
    ],
)
def test_edit_distance(first, second, expected):
    result = edit_distance(first, second)
    assert result == expected, f"edit_distance({first!r}, {second!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("word", "dictionary", "expected"),
    [
        ("klawiatra", ["kalendarz", "klawiatura", "klatka"], "klawiatura"),
        ("lys", ["lis", "los", "las"], "las"),
        ("kot", [], None),
        ("dom", ["dym", "dom", "domy"], "dom"),
        ("xyz", ["kot"], "kot"),
        ("rower", ["motor", "rowery", "radar"], "rowery"),
        ("mapa", ["kasa", "lampa", "mama"], "mama"),
        ("kotek", ["kotlet", "kotki", "kot"], "kot"),
        ("kos", ["kot", "kot", "koc"], "koc"),
        ("", ["dom", "ul", "as", "kot"], "as"),
    ],
)
def test_closest_word(word, dictionary, expected):
    result = closest_word(word, list(dictionary))
    assert result == expected, f"closest_word({word!r}, {dictionary!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
