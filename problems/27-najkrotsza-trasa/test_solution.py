import copy

import pytest

from solution import shortest_path

CITY = {
    "dom": {"park": 4, "sklep": 1},
    "sklep": {"park": 2, "szkoła": 6},
    "park": {"szkoła": 1},
    "szkoła": {"kino": 3},
}
# Do E najpierw prowadzi długa droga z B (2 + 12), dopiero później krótsza przez C (2 + 4 + 3).
NETWORK = {
    "A": {"B": 2, "C": 9},
    "B": {"C": 4, "D": 7, "E": 12},
    "C": {"E": 3, "F": 6},
    "D": {"G": 3, "E": 1},
    "E": {"G": 5, "H": 9},
    "F": {"H": 1},
    "G": {"H": 2},
}
# Bezpośrednia droga S -> T jest dłuższa niż objazd czterema drogami.
DETOUR = {"S": {"T": 10, "A": 1}, "A": {"B": 1}, "B": {"C": 1}, "C": {"T": 1}}
# Najkrótsza pierwsza droga (do A) nie prowadzi do najkrótszej trasy.
TRAP = {"S": {"A": 1, "B": 2}, "A": {"T": 10}, "B": {"T": 2}}
ZERO = {"A": {"B": 0, "C": 2}, "B": {"C": 1}}  # droga o długości 0
CYCLE = {"A": {"B": 1}, "B": {"C": 1, "A": 1}, "C": {"A": 1, "D": 5}}
SPLIT = {"A": {"B": 1}, "B": {"A": 1}, "C": {"D": 1}}  # dwie osobne części
SELF_LOOP = {"A": {"A": 3, "B": 2}}


@pytest.mark.parametrize(
    ("graph", "start", "goal", "expected"),
    [
        (CITY, "dom", "szkoła", (4, ["dom", "sklep", "park", "szkoła"])),
        (CITY, "dom", "kino", (7, ["dom", "sklep", "park", "szkoła", "kino"])),
        (CITY, "kino", "dom", None),
        (CITY, "park", "park", (0, ["park"])),
        (CITY, "kino", "kino", (0, ["kino"])),
        (NETWORK, "A", "H", (13, ["A", "B", "C", "F", "H"])),
        (NETWORK, "A", "G", (12, ["A", "B", "D", "G"])),
        (NETWORK, "G", "A", None),
        (DETOUR, "S", "T", (4, ["S", "A", "B", "C", "T"])),
        (TRAP, "S", "T", (4, ["S", "B", "T"])),
        (ZERO, "A", "C", (1, ["A", "B", "C"])),
        (CYCLE, "A", "D", (7, ["A", "B", "C", "D"])),
        (SPLIT, "A", "D", None),
        (SELF_LOOP, "A", "B", (2, ["A", "B"])),
    ],
)
def test_shortest_path(graph, start, goal, expected):
    call = f"shortest_path({graph!r}, {start!r}, {goal!r})"
    result = shortest_path(copy.deepcopy(graph), start, goal)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
