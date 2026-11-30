import pytest

from solution import find_rotation, search_rotated

DEPARTURES = [18, 20, 23, 5, 7, 12]


@pytest.mark.parametrize(
    ("numbers", "expected"),
    [
        (DEPARTURES, 3),
        ([5, 7, 12, 18], 0),  # obrót zerowy
        ([5, 7, 12, 18, 20, 23], 0),
        ([23, 5, 7, 12, 18, 20], 1),
        ([7, 12, 18, 20, 23, 5], 5),  # najmniejszy na samym końcu
        ([42], 0),
        ([], -1),
        ([2, 1], 1),
        ([1, 2], 0),
        ([-5, -1, 3, -20, -10], 3),
        ([3, 4, 5, 6, 7, 8, 9, 1, 2], 7),
    ],
)
def test_find_rotation(numbers, expected):
    call = f"find_rotation({numbers!r})"
    result = find_rotation(list(numbers))  # kopia — dane testu zostają nietknięte
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("numbers", "target", "expected"),
    [
        (DEPARTURES, 7, 4),
        (DEPARTURES, 6, -1),
        (DEPARTURES, 18, 0),  # pierwszy element
        (DEPARTURES, 12, 5),  # ostatni element
        (DEPARTURES, 5, 3),  # najmniejszy
        ([], 3, -1),
        ([42], 42, 0),
        ([42], 7, -1),
        ([5, 7, 12, 18, 20, 23], 20, 4),  # bez obrotu
        ([2, 1], 1, 1),
        ([30, 40, 50, 10, 20], 25, -1),  # między elementami
        ([30, 40, 50, 10, 20], 60, -1),  # większy od wszystkich
        ([30, 40, 50, 10, 20], 1, -1),  # mniejszy od wszystkich
        ([-5, -1, 3, -20, -10], -10, 4),
        ([3, 4, 5, 6, 7, 8, 9, 1, 2], 9, 6),
        ([3, 4, 5, 6, 7, 8, 9, 1, 2], 2, 8),
    ],
)
def test_search_rotated(numbers, target, expected):
    call = f"search_rotated({numbers!r}, {target!r})"
    result = search_rotated(list(numbers), target)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
