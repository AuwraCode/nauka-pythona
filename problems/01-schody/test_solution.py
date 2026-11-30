import pytest

from solution import count_ways


@pytest.mark.parametrize(
    ("n", "expected"),
    [
        (0, 1),
        (1, 1),
        (2, 2),
        (3, 3),
        (4, 5),
        (5, 8),
        (10, 89),
        (45, 1836311903),
        (90, 4660046610375530309),
    ],
)
def test_count_ways(n, expected):
    result = count_ways(n)
    assert result == expected, f"count_ways({n}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
