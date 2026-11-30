# Przypadki brzegowe — napisz testy format_thousands i initials, które wyłapią błędy na krańcach.
import pytest

from target import format_thousands, initials


def test_format_thousands_typical_number():
    assert format_thousands(1234567) == "1 234 567"


def test_initials_typical_name():
    assert initials("Jan Kowalski") == "JK"


# TODO: typowe przypadki działają w każdej z zepsutych wersji — błędy siedzą na krańcach.
# Przejdź po ściądze z lekcji i dopisz przypadki (razem co najmniej 12), najlepiej w parametrize.
