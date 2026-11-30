import pytest

from solution import reverse_words


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("pociąg rusza o ósmej", "ósmej o rusza pociąg"),
        ("  nie   ma    pośpiechu  ", "pośpiechu ma nie"),  # nadmiarowe spacje znikają
        ("Tak, jasne.", "jasne. Tak,"),  # interpunkcja zostaje przy swoim słowie
        ("abc def", "def abc"),  # litery w słowach się nie odwracają
        ("raz raz dwa", "dwa raz raz"),  # powtórzone słowa
        ("1 2 3 4 5", "5 4 3 2 1"),
        ("a b", "b a"),
        ("samotnie", "samotnie"),  # jedno słowo
        ("   start", "start"),  # jedno słowo i spacje przed nim
        ("     ", ""),  # same spacje
        ("", ""),  # pusty napis
    ],
)
def test_reverse_words(text, expected):
    call = f"reverse_words({text!r})"
    result = reverse_words(text)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
