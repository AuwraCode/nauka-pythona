# TDD — najpierw test, potem kod. Implementacja i testy są w tym samym pliku.
import pytest


def sum_numbers(text):
    """Zwraca sumę liczb zapisanych w napisie: sum_numbers("1,2,3") -> 6."""
    # TODO: rozwijaj implementację małymi krokami — zawsze dopiero po teście, który tego wymaga
    pass


# --- testy ---


def test_empty_text_gives_zero():
    assert sum_numbers("") == 0


# TODO: kolejne testy — po jednym na każde wymaganie z zadania (razem co najmniej 6).
# Po każdym nowym teście uruchom testy: najpierw czerwono, potem zielono, potem porządki.
