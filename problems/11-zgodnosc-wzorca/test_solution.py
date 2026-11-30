import pytest

from solution import matches_pattern


@pytest.mark.parametrize(
    ("pattern", "text", "expected"),
    [
        ("abab", "tik tak tik tak", True),
        ("abc", "bim bam bom", True),
        ("aaba", "kap kap plum kap", True),
        ("abba", "kap plum plum kap", True),
        ("abcabc", "raz dwa trzy raz dwa trzy", True),
        ("ba", "plum kap", True),  # liczy się układ, a nie to, które to litery
        ("a", "plum", True),  # jedna litera, jedno słowo
        ("abab", "tik tak tak tik", False),
        ("abba", "kap plum plum plum", False),
        ("abab", "tik tik tik tik", False),
        ("aa", "bim bam", False),  # jedna litera nie może oznaczać dwóch słów
        ("ab", "bum bum", False),  # dwie litery nie mogą oznaczać jednego słowa
        ("abc", "bim bam bim", False),
        ("aa", "bum bum bum", False),  # więcej słów niż liter
        ("aaa", "bum bum", False),  # więcej liter niż słów
        ("ab", "plum", False),
    ],
)
def test_matches_pattern(pattern, text, expected):
    call = f"matches_pattern({pattern!r}, {text!r})"
    result = matches_pattern(pattern, text)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
