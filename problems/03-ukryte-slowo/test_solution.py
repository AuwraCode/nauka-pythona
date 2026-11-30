import pytest

from solution import is_subsequence


@pytest.mark.parametrize(
    ("word", "text", "expected"),
    [
        ("kot", "kolorowy tort", True),
        ("tok", "kolorowy tort", False),  # te same litery, ale w innej kolejności
        ("tort", "kolorowy tort", True),  # litery tuż obok siebie też się liczą
        ("mapa", "zima na plaży", True),
        ("ćma", "ćwiczy ma", True),  # polskie litery
        ("aa", "kawa", True),
        ("aaa", "kawa", False),  # każdy znak tekstu można wykorzystać tylko raz
        ("abc", "cba", False),
        ("lis", "las", False),
        ("Kot", "kolorowy tort", False),  # wielkość liter ma znaczenie
        ("kot", "KOLOROWY TORT", False),
        ("kot", "kot", True),  # słowo równe tekstowi
        ("kotek", "kot", False),  # słowo dłuższe niż tekst
        ("", "kawa", True),  # puste słowo
        ("", "", True),
        ("a", "", False),  # pusty tekst
    ],
)
def test_is_subsequence(word, text, expected):
    call = f"is_subsequence({word!r}, {text!r})"
    result = is_subsequence(word, text)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
