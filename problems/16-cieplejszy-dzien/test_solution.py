import pytest

from solution import days_until_warmer


@pytest.mark.parametrize(
    ("temperatures", "expected"),
    [
        ([12, 14, 13, 11, 15, 15, 10], [1, 3, 2, 1, 0, 0, 0]),
        ([-3, -5, -1], [2, 1, 0]),
        ([5, 5, 5], [0, 0, 0]),  # taka sama temperatura to nie cieplej
        ([], []),
        ([20], [0]),
        ([1, 2, 3, 4], [1, 1, 1, 0]),
        ([4, 3, 2, 1], [0, 0, 0, 0]),
        ([3, 3, 4], [2, 1, 0]),  # oba dni z 3° czekają na ten sam dzień
        ([10, 1, 1, 1, 11], [4, 3, 2, 1, 0]),
        ([7, 9, 7, 9, 7], [1, 0, 1, 0, 0]),
        ([0, -1, 0, 1], [3, 1, 1, 0]),  # 0° po 0° nie kończy czekania
        ([8, 2, 5, 3, 9, 1], [4, 1, 2, 1, 0, 0]),
    ],
)
def test_days_until_warmer(temperatures, expected):
    call = f"days_until_warmer({temperatures!r})"
    result = days_until_warmer(list(temperatures))  # kopia — dane testu zostają nietknięte
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
