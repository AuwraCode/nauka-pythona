import pytest

from solution import max_subarray


@pytest.mark.parametrize(
    ("numbers", "expected"),
    [
        ([4, -6, 3, 5, -2, 4, -9, 1], (10, 2, 5)),
        ([-4, -2, -7], (-2, 1, 1)),  # same ujemne: największa pojedyncza liczba
        ([3, -3, 3], (3, 0, 0)),  # remis: najwcześniejszy start, potem najkrótszy
        ([0, 0, 5], (5, 0, 2)),  # remis: najwcześniejszy start, choć dłuższy
        ([5, 0, 0], (5, 0, 0)),  # remis: ten sam start — najkrótszy
        ([7], (7, 0, 0)),
        ([-5], (-5, 0, 0)),
        ([0], (0, 0, 0)),
        ([-1, -1], (-1, 0, 0)),
        ([-2, 0, 0], (0, 1, 1)),
        ([1, 2, 3], (6, 0, 2)),  # cała lista
        ([2, -1, 2, -5, 4], (4, 4, 4)),  # najlepszy na samym końcu
        ([-3, 4, -1, 2, -6, 1, 5], (6, 5, 6)),
        ([1, -1, 1, -1, 1], (1, 0, 0)),
        ([-2, -3, 6, -6, 6], (6, 2, 2)),
    ],
)
def test_max_subarray(numbers, expected):
    call = f"max_subarray({numbers!r})"
    result = max_subarray(list(numbers))  # kopia — dane testu zostają nietknięte
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
