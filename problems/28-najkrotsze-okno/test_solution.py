import pytest

from solution import min_window


@pytest.mark.parametrize(
    ("text", "letters", "expected"),
    [
        ("abrakadabra", "rd", "dabr"),
        ("abrakadabra", "aaa", "akada"),
        ("kajak", "ka", "ka"),
        ("ala ma kota", "a k", "a k"),
        ("banan", "nnn", ""),
        ("abrakadabra", "", ""),
        ("abrakadabra", "z", ""),
        ("", "a", ""),
        ("", "", ""),
        ("a", "a", "a"),
        ("ab", "abc", ""),
        ("aab", "aab", "aab"),
        ("baca", "aa", "aca"),
        ("banan", "nn", "nan"),
        ("acbca", "ab", "acb"),
        ("xxaxxbxxa", "ab", "axxb"),
        ("Kotek", "k", "k"),
        ("Kotek", "kK", "Kotek"),
        ("zażółć gęślą jaźń", "ąś", "ślą"),
    ],
)
def test_min_window(text, letters, expected):
    result = min_window(text, letters)
    assert result == expected, f"min_window({text!r}, {letters!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
