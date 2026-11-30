# Rozwiązanie wzorcowe — testy parse_time: poprawne wyniki i każdy rodzaj błędu.
import pytest

from target import parse_time


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("00:00", 0),  # północ
        ("7:05", 425),  # godzina z jedną cyfrą
        ("12:30", 750),
        ("23:59", 1439),  # ostatnia minuta doby — największe poprawne wartości
        (" 8:30 ", 510),  # spacje na brzegach są ignorowane
    ],
)
def test_parse_time(text, expected):
    assert parse_time(text) == expected


@pytest.mark.parametrize("text", [None, 730, ["12:30"]])
def test_rejects_non_text(text):
    with pytest.raises(TypeError, match="napisem"):
        parse_time(text)


@pytest.mark.parametrize("text", ["12-30", "12:3", "ab:cd", "", "7:05:00", "-1:30"])
def test_rejects_bad_format(text):
    # sam ValueError to za mało — „przypadkowy” błąd z int() też jest ValueError,
    # dlatego match sprawdza, że to właśnie komunikat o formacie
    with pytest.raises(ValueError, match="format"):
        parse_time(text)


@pytest.mark.parametrize("text", ["24:00", "99:15"])
def test_rejects_hour_out_of_range(text):
    with pytest.raises(ValueError, match="godzina"):
        parse_time(text)


@pytest.mark.parametrize("text", ["12:60", "00:99"])
def test_rejects_minutes_out_of_range(text):
    with pytest.raises(ValueError, match="minuty"):
        parse_time(text)
