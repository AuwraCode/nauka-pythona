import pytest

from solution import longest_consecutive


@pytest.mark.parametrize(
    ("numbers", "expected"),
    [
        ([7, 3, 9, 4, 8, 5, 21], 3),
        ([12, 10, 11, 10, 13, 40], 4),
        ([-1, 1, 0, -3], 3),  # liczby ujemne
        ([5, 5, 5], 1),
        ([], 0),
        ([42], 1),
        ([1, 3, 5, 7], 1),  # same dziury
        ([10, 9, 8, 7, 6, 5], 6),  # cała lista, od końca
        ([2, 1, 2, 3, 3, 4, 0], 5),  # powtórzenia w środku serii
        ([1, 2, 2, 3], 3),
        ([0, -1, -2, 5, 6, 7, 8], 4),
        ([1000000000, -1000000000, 999999999], 2),
    ],
)
def test_longest_consecutive(numbers, expected):
    call = f"longest_consecutive({numbers!r})"
    result = longest_consecutive(list(numbers))  # kopia — dane testu zostają nietknięte
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
