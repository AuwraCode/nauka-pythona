import pytest

from solution import pascal_row, pascal_triangle

ROW_20 = [
    1, 20, 190, 1140, 4845, 15504, 38760, 77520, 125970, 167960, 184756,
    167960, 125970, 77520, 38760, 15504, 4845, 1140, 190, 20, 1,
]


@pytest.mark.parametrize(
    ("n", "expected"),
    [
        (0, [1]),  # wiersz 0 to sama jedynka
        (1, [1, 1]),
        (2, [1, 2, 1]),
        (3, [1, 3, 3, 1]),
        (4, [1, 4, 6, 4, 1]),
        (5, [1, 5, 10, 10, 5, 1]),
        (6, [1, 6, 15, 20, 15, 6, 1]),
        (10, [1, 10, 45, 120, 210, 252, 210, 120, 45, 10, 1]),
        (20, ROW_20),
    ],
)
def test_pascal_row(n, expected):
    call = f"pascal_row({n!r})"
    result = pascal_row(n)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("rows", "expected"),
    [
        (0, []),  # zero wierszy — pusta lista
        (1, [[1]]),
        (2, [[1], [1, 1]]),
        (3, [[1], [1, 1], [1, 2, 1]]),
        (4, [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1]]),
        (5, [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1], [1, 4, 6, 4, 1]]),
        (6, [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1], [1, 4, 6, 4, 1], [1, 5, 10, 10, 5, 1]]),
    ],
)
def test_pascal_triangle(rows, expected):
    call = f"pascal_triangle({rows!r})"
    result = pascal_triangle(rows)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
