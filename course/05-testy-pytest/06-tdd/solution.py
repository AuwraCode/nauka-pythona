# Rozwiązanie wzorcowe — String Calculator metodą TDD.
# Testy (na dole) powstawały po kolei, od góry, a implementacja rosła tylko o tyle, ile wymagał
# ostatni test. Na koniec refaktoryzacja: podział napisu w jednym miejscu i osobna lista
# liczb ujemnych, żeby komunikat wymieniał je wszystkie.
import pytest


def sum_numbers(text):
    """Zwraca sumę liczb zapisanych w napisie i rozdzielonych przecinkami albo nowymi liniami."""
    if not isinstance(text, str):
        raise TypeError(f"text musi być napisem, a jest typu {type(text).__name__}")
    if not text.strip():
        return 0
    parts = text.replace("\n", ",").split(",")  # nowa linia działa jak przecinek
    numbers = [int(part) for part in parts]  # int() znosi spacje wokół liczby, "" i "a" -> ValueError
    negatives = [number for number in numbers if number < 0]
    if negatives:
        raise ValueError("liczby ujemne są niedozwolone: " + ", ".join(str(n) for n in negatives))
    return sum(number for number in numbers if number <= 1000)


# --- testy, w kolejności, w jakiej powstawały ---


def test_empty_text_gives_zero():
    assert sum_numbers("") == 0


def test_single_number_is_returned():
    assert sum_numbers("7") == 7


def test_two_numbers_are_added():
    assert sum_numbers("1,2") == 3


def test_any_amount_of_numbers_is_added():
    assert sum_numbers("1,2,3,4,5") == 15


def test_newline_also_separates_numbers():
    assert sum_numbers("1\n2,3") == 6


def test_numbers_greater_than_1000_are_ignored():
    assert sum_numbers("2,1001") == 2


def test_1000_is_still_added():
    assert sum_numbers("1000,1") == 1001


def test_negative_numbers_are_all_listed_in_message():
    with pytest.raises(ValueError, match="niedozwolone: -1, -5"):
        sum_numbers("-1,2,-5")


@pytest.mark.parametrize("text", [None, 12])
def test_text_must_be_a_string(text):
    with pytest.raises(TypeError):
        sum_numbers(text)
