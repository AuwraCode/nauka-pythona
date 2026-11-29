import pytest

from solution import collatz_steps, fizzbuzz, longest_streak, sum_of_digits


@pytest.mark.parametrize(
    ("n", "expected"),
    [
        (0, 0),
        (7, 7),
        (1234, 10),
        (1000, 1),  # zera w środku i na końcu
        (99999, 45),
        (-56, 11),  # liczby ujemne: cyfry wartości bezwzględnej
    ],
)
def test_sum_of_digits(n, expected):
    result = sum_of_digits(n)
    assert result == expected, f"sum_of_digits({n}) powinno zwrócić {expected}, a zwróciło {result!r}"


@pytest.mark.parametrize("n", [12.5, "12", None])
def test_sum_of_digits_rejects_non_int(n):
    with pytest.raises(TypeError):
        sum_of_digits(n)


def test_fizzbuzz_first_fifteen():
    expected = ["1", "2", "Fizz", "4", "Buzz", "Fizz", "7", "8", "Fizz", "Buzz", "11", "Fizz", "13", "14", "FizzBuzz"]
    result = fizzbuzz(15)
    assert result == expected, f"fizzbuzz(15) zwróciło {result!r}"


@pytest.mark.parametrize(("n", "expected"), [(0, []), (1, ["1"]), (3, ["1", "2", "Fizz"])])
def test_fizzbuzz_small(n, expected):
    result = fizzbuzz(n)
    assert result == expected, f"fizzbuzz({n}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_fizzbuzz_length_and_last_element():
    result = fizzbuzz(30)
    assert len(result) == 30, "fizzbuzz(30) powinno zwrócić 30 elementów"
    assert result[-1] == "FizzBuzz", "30 dzieli się przez 15"
    assert all(isinstance(item, str) for item in result), "wszystkie elementy mają być napisami"


def test_fizzbuzz_rejects_negative():
    with pytest.raises(ValueError):
        fizzbuzz(-1)


@pytest.mark.parametrize("n", [5.0, "5", None])
def test_fizzbuzz_rejects_non_int(n):
    with pytest.raises(TypeError):
        fizzbuzz(n)


@pytest.mark.parametrize(
    ("n", "expected"),
    [
        (1, 0),  # już jesteśmy w 1
        (2, 1),
        (6, 8),
        (7, 16),
        (27, 111),
        (97, 118),
    ],
)
def test_collatz_steps(n, expected):
    result = collatz_steps(n)
    assert result == expected, f"collatz_steps({n}) powinno zwrócić {expected}, a zwróciło {result!r}"


@pytest.mark.parametrize("n", [0, -5])
def test_collatz_steps_rejects_non_positive(n):
    with pytest.raises(ValueError):
        collatz_steps(n)


@pytest.mark.parametrize("n", [6.0, "6", None])
def test_collatz_steps_rejects_non_int(n):
    with pytest.raises(TypeError):
        collatz_steps(n)


@pytest.mark.parametrize(
    ("items", "expected"),
    [
        ([], 0),  # pusta lista
        ([5], 1),
        ([1, 2, 3], 1),
        ([1, 1, 2, 2, 2, 1], 3),
        ([1, 2, 2], 2),  # najdłuższa seria na samym końcu
        ([7, 7, 7, 7], 4),
        (["a", "a", "b", "a", "a", "a"], 3),
        ([None, None, 0], 2),  # None to też zwykły element
    ],
)
def test_longest_streak(items, expected):
    result = longest_streak(items)
    assert result == expected, f"longest_streak({items!r}) powinno zwrócić {expected}, a zwróciło {result!r}"


def test_longest_streak_rejects_none():
    with pytest.raises(TypeError):
        longest_streak(None)
