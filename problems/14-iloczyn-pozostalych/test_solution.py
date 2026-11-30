import pytest

from solution import products_except_self


@pytest.mark.parametrize(
    ("numbers", "expected"),
    [
        ([2, 3, 4], [12, 8, 6]),
        ([5, 0, 2], [0, 10, 0]),  # jedno zero: niezerowy wynik ma tylko jego pozycja
        ([0, 3, 0], [0, 0, 0]),  # dwa zera: same zera
        ([-1, 2, -3, 4], [-24, 12, -8, 6]),
        ([7, 9], [9, 7]),  # najkrótsza możliwa lista
        ([0, 0], [0, 0]),
        ([0, 5], [5, 0]),
        ([1, 1, 1, 1], [1, 1, 1, 1]),
        ([3, -2, 0, 5, 1], [0, 0, -30, 0, 0]),
        ([-1, -1, -1], [1, 1, 1]),
        ([2, 2, 3, 3], [18, 18, 12, 12]),  # powtórzenia
        ([10, 10, 10, 10, 10, 10], [100000, 100000, 100000, 100000, 100000, 100000]),
    ],
)
def test_products_except_self(numbers, expected):
    call = f"products_except_self({numbers!r})"
    result = products_except_self(list(numbers))  # kopia — dane testu zostają nietknięte
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
