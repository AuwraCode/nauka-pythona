import pytest

from solution import conflicts, is_valid_sudoku

EMPTY = ["........."] * 9
EXAMPLE = [
    "...4.....",
    "..8..5.7.",
    "2......38",
    "8...513..",
    "5713...8.",
    ".342..7..",
    "193.42...",
    "4.2..7..3",
    ".......4.",
]
FULL = [
    "719438625",
    "348625179",
    "265179438",
    "826751394",
    "571394286",
    "934286751",
    "193842567",
    "482567913",
    "657913842",
]
# Poprawna według reguł, choć nierozwiązywalna: w polu (0, 8) nie może stać żadna cyfra.
NO_SOLUTION = ["12345678.", "........9", *EMPTY[2:]]


def place(board, cells):
    """Kopia planszy z cyframi wpisanymi w podane pola: cells = {(wiersz, kolumna): cyfra}."""
    rows = [list(row) for row in board]
    for (row, col), digit in cells.items():
        rows[row][col] = digit
    return ["".join(row) for row in rows]


# (nazwa, plansza, czy poprawna, pola w konfliktach)
CASES = [
    ("przyklad", EXAMPLE, True, []),
    ("przyklad-z-druga-dwojka", place(EXAMPLE, {(2, 3): "2"}), False, [(2, 0), (2, 3), (5, 3)]),
    ("pelna", FULL, True, []),
    ("pelna-z-literowka", place(FULL, {(8, 8): "8"}), False, [(2, 8), (8, 6), (8, 8)]),
    ("pusta", EMPTY, True, []),
    ("wiersz", place(EMPTY, {(0, 1): "5", (0, 7): "5"}), False, [(0, 1), (0, 7)]),
    ("kolumna", place(EMPTY, {(2, 4): "8", (7, 4): "8"}), False, [(2, 4), (7, 4)]),
    ("kwadrat", place(EMPTY, {(3, 3): "3", (5, 5): "3"}), False, [(3, 3), (5, 5)]),
    ("kwadrat-w-przykladzie", place(EXAMPLE, {(0, 1): "8"}), False, [(0, 1), (1, 2)]),
    # Para w tym samym wierszu i kwadracie naraz — każde pole w wyniku tylko raz.
    ("wiersz-i-kwadrat-naraz", place(EMPTY, {(4, 3): "4", (4, 5): "4"}), False, [(4, 3), (4, 5)]),
    (
        "ta-sama-cyfra-w-roznych-grupach",
        place(EMPTY, {(0, 0): "7", (1, 3): "7", (4, 4): "7", (8, 8): "7"}),
        True,
        [],
    ),
    ("trzy-w-wierszu", place(EMPTY, {(6, 0): "2", (6, 4): "2", (6, 8): "2"}), False, [(6, 0), (6, 4), (6, 8)]),
    (
        "pole-w-dwoch-konfliktach",
        place(EMPTY, {(2, 2): "4", (2, 7): "4", (6, 2): "4"}),
        False,
        [(2, 2), (2, 7), (6, 2)],
    ),
    ("bez-rozwiazania", NO_SOLUTION, True, []),
    # Powtórzenie w kolumnie leży wyżej niż powtórzenie w wierszu — wynik i tak ma być posortowany.
    (
        "sortowanie",
        place(EMPTY, {(7, 1): "1", (7, 6): "1", (0, 5): "9", (3, 5): "9"}),
        False,
        [(0, 5), (3, 5), (7, 1), (7, 6)],
    ),
]


@pytest.mark.parametrize(
    ("board", "expected"), [pytest.param(board, valid, id=name) for name, board, valid, _ in CASES]
)
def test_is_valid_sudoku(board, expected):
    call = f"is_valid_sudoku({board!r})"
    result = is_valid_sudoku(list(board))  # kopia — dane testu zostają nietknięte
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("board", "expected"), [pytest.param(board, cells, id=name) for name, board, _, cells in CASES]
)
def test_conflicts(board, expected):
    call = f"conflicts({board!r})"
    result = conflicts(list(board))
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
