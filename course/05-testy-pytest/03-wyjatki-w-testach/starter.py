# Wyjątki w testach — napisz testy funkcji parse_time: wyniki i zgłaszane błędy.
import pytest

from target import parse_time


def test_parse_time_returns_minutes_since_midnight():
    assert parse_time("1:00") == 60


# TODO: dopisz testy (razem co najmniej 6) — także takie, które przez pytest.raises
# sprawdzają TypeError i każdy rodzaj ValueError (z match= na fragment komunikatu).
