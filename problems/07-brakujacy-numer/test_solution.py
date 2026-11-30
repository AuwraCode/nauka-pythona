import pytest

from solution import missing_number


@pytest.mark.parametrize(
    ("numbers", "expected"),
    [
        ([4, 2, 0, 1], 3),
        ([6, 3, 0, 8, 1, 7, 2, 4], 5),
        ([2, 0], 1),
        ([1, 2, 3], 0),  # brakuje zera
        ([10, 9, 8, 7, 6, 5, 4, 3, 2, 1], 0),
        ([0, 1, 2], 3),  # brakuje największego numeru, czyli n
        ([0], 1),
        ([1], 0),
        ([], 0),  # n = 0: brakuje jedynego numeru, 0
    ],
)
def test_missing_number(numbers, expected):
    call = f"missing_number({numbers!r})"
    result = missing_number(numbers)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
