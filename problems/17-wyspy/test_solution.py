import pytest

from solution import count_islands, largest_island

SEA = ["##..#", "#...#", "..#..", "....#"]
RING = ["#####", "#...#", "#.#.#", "#...#", "#####"]  # pierścień z wysepką w środku
U_SHAPE = ["#.#", "#.#", "###"]  # dwie „nogi” łączą się dopiero w ostatnim wierszu
CHESS = ["#.#", ".#.", "#.#"]  # pola stykają się tylko rogami

# (mapa, liczba wysp, wielkość największej wyspy)
CASES = [
    (SEA, 4, 3),
    (["#.", ".#"], 2, 1),
    ([], 0, 0),
    (["...", "..."], 0, 0),
    (["#"], 1, 1),
    (["."], 0, 0),
    (["###", "###"], 1, 6),
    (["#.#.#"], 3, 1),
    (["#", ".", "#", "#"], 2, 2),
    (RING, 2, 16),
    (U_SHAPE, 1, 7),
    (CHESS, 5, 1),
    (["##.##", "#...#", "##.##"], 2, 5),
    (["#..", "..#", "..#"], 2, 2),
]


@pytest.mark.parametrize(("grid", "expected"), [(grid, count) for grid, count, _ in CASES])
def test_count_islands(grid, expected):
    call = f"count_islands({grid!r})"
    result = count_islands(list(grid))  # kopia — dane testu zostają nietknięte
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(("grid", "expected"), [(grid, largest) for grid, _, largest in CASES])
def test_largest_island(grid, expected):
    call = f"largest_island({grid!r})"
    result = largest_island(list(grid))
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
