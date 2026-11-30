import pytest

from solution import count_decodings


@pytest.mark.parametrize(
    ("digits", "expected"),
    [
        ("25", 2),
        ("2611", 4),
        ("105", 1),  # "05" to nie kod, więc tylko 10 + 5
        ("30", 0),  # 30 > 26, a samo 0 to nie kod
        ("07", 0),  # zero na początku
        ("", 1),  # pusta wiadomość
        ("0", 0),
        ("8", 1),
        ("10", 1),
        ("26", 2),
        ("27", 1),  # 27 > 26
        ("100", 0),  # drugie zero nie ma z czym się połączyć
        ("110", 1),  # tylko 1 + 10
        ("2101", 1),  # tylko 2 + 10 + 1
        ("1201234", 3),
        ("2222", 5),
        ("123123", 9),  # 3 sposoby na "123" razy 3 sposoby na drugie "123"
        ("1111111111", 89),
        ("1" * 50, 20365011074),  # wynik większy niż 20 miliardów
    ],
)
def test_count_decodings(digits, expected):
    call = f"count_decodings({digits!r})"
    result = count_decodings(digits)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
