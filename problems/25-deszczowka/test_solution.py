import pytest

from solution import trapped_water


@pytest.mark.parametrize(
    ("heights", "expected"),
    [
        ([4, 1, 3, 0, 2], 4),
        ([5, 2, 1, 2, 1, 5], 14),
        ([1, 2, 3, 2, 1], 0),
        ([6, 2], 0),
        ([], 0),
        ([7], 0),
        ([4, 0, 4], 4),
        ([3, 2, 1, 2, 3], 4),
        ([1, 2, 3, 4, 5], 0),
        ([5, 4, 3, 2, 1], 0),
        ([2, 2, 2, 2], 0),
        ([0, 3, 0, 0, 3, 0], 6),
        ([6, 0, 6, 0, 6], 12),
        ([4, 2, 3], 1),
        ([3, 0, 3, 1, 5, 1, 2], 6),
        ([2, 6, 1, 4, 0, 3, 7, 2, 5, 1, 3], 21),
        ([10000, 0, 10000], 10000),
    ],
)
def test_trapped_water(heights, expected):
    result = trapped_water(list(heights))
    assert result == expected, f"trapped_water({heights}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
