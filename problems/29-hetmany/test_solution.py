import pytest

from solution import count_queens, first_solution


@pytest.mark.parametrize(
    ("n", "expected"),
    [
        (0, 1),
        (1, 1),
        (2, 0),
        (3, 0),
        (4, 2),
        (5, 10),
        (6, 4),
        (7, 40),
        (8, 92),
        (9, 352),
    ],
)
def test_count_queens(n, expected):
    result = count_queens(n)
    assert result == expected, f"count_queens({n}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("n", "expected"),
    [
        (0, []),
        (1, [0]),
        (2, None),
        (3, None),
        (4, [1, 3, 0, 2]),
        (5, [0, 2, 4, 1, 3]),
        (6, [1, 3, 5, 0, 2, 4]),
        (7, [0, 2, 4, 6, 1, 3, 5]),
        (8, [0, 4, 7, 5, 2, 6, 1, 3]),
        (9, [0, 2, 5, 7, 1, 3, 8, 6, 4]),
    ],
)
def test_first_solution(n, expected):
    result = first_solution(n)
    assert result == expected, f"first_solution({n}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
