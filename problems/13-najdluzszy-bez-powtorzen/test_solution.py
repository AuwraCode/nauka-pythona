import pytest

from solution import longest_unique


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("abrakadabra", "brak"),  # 'dabr' też ma 4 znaki, ale zaczyna się dalej
        ("kajak", "kaj"),
        ("Ala ma kota", "ma kot"),  # 'A' i 'a' to różne znaki, spacja też się liczy
        ("aaaa", "a"),
        ("", ""),
        ("x", "x"),
        ("kotwica", "kotwica"),  # cały napis bez powtórzeń
        ("AaBb", "AaBb"),
        ("abba", "ab"),  # pierwsze 'a' jest już poza oknem, gdy przychodzi drugie
        ("ab ab", "ab "),  # trzy fragmenty po 3 znaki — wygrywa pierwszy
        ("1231234", "1234"),
        ("aab", "ab"),
        ("abcdeafgh", "bcdeafgh"),  # najdłuższy nie zaczyna się na początku
        ("zażółć gęślą jaźń", "zażółć gęślą"),
    ],
)
def test_longest_unique(text, expected):
    call = f"longest_unique({text!r})"
    result = longest_unique(text)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
