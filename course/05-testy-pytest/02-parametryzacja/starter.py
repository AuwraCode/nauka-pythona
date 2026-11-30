# Parametryzacja — napisz sparametryzowane testy funkcji slugify.
import pytest

from target import slugify


def test_slugify_lowercases_text():
    assert slugify("Python") == "python"


# TODO: zamień powyższy test na test z @pytest.mark.parametrize i dopisz przypadki
# (razem co najmniej 8) — po jednym na każdą regułę z zadania. Przetestuj też parametr separator.
