import pytest

from solution import largest_rectangle


@pytest.mark.parametrize(
    ("heights", "expected"),
    [
        ([3, 1, 3, 2, 2], 6),
        ([6, 1, 6], 6),
        ([2, 3, 4, 5], 9),
        ([4, 4, 4], 12),
        ([], 0),
        ([7], 7),
        ([0], 0),
        ([0, 0, 0], 0),
        ([5, 4, 3, 2], 9),
        ([3, 5, 4], 9),
        ([2, 0, 2], 2),
        ([1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 9], 11),
        ([3, 5, 5, 2, 5, 5, 6], 15),
        ([2, 1, 2, 1, 2], 5),
        ([1, 3, 6, 3, 1], 9),
        ([4, 2, 0, 3, 2, 4, 3, 4], 10),
        ([10000, 10000, 10000, 10000, 10000], 50000),
    ],
)
def test_largest_rectangle(heights, expected):
    result = largest_rectangle(list(heights))
    assert result == expected, f"largest_rectangle({heights}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
