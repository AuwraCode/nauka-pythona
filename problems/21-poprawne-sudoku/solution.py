# Poprawna plansza sudoku — rozwiązanie wzorcowe.
# Złożoność: O(1) — plansza ma zawsze 81 pól (dla planszy n × n byłoby to O(n²)).

from collections import defaultdict


def box_of(row, col):
    """Numer kwadratu 3 × 3 (od 0 do 8, czytając wierszami), w którym leży pole."""
    return (row // 3) * 3 + col // 3


def is_valid_sudoku(board):
    """Zwraca True, gdy żadna cyfra nie powtarza się w wierszu, kolumnie ani kwadracie 3 × 3."""
    # Osobny zbiór „już widzianych cyfr” dla każdego wiersza, kolumny i kwadratu.
    rows = [set() for _ in range(9)]
    cols = [set() for _ in range(9)]
    boxes = [set() for _ in range(9)]
    for row in range(9):
        for col in range(9):
            digit = board[row][col]
            if digit == ".":
                continue
            box = box_of(row, col)
            if digit in rows[row] or digit in cols[col] or digit in boxes[box]:
                return False  # jedno powtórzenie wystarczy
            rows[row].add(digit)
            cols[col].add(digit)
            boxes[box].add(digit)
    return True


def conflicts(board):
    """Zwraca posortowaną listę pól (wiersz, kolumna), które biorą udział w powtórzeniu."""
    # Klucz = (rodzaj grupy, jej numer, cyfra), wartość = pola z tą cyfrą w tej grupie.
    groups = defaultdict(list)
    for row in range(9):
        for col in range(9):
            digit = board[row][col]
            if digit != ".":
                groups[("wiersz", row, digit)].append((row, col))
                groups[("kolumna", col, digit)].append((row, col))
                groups[("kwadrat", box_of(row, col), digit)].append((row, col))
    bad = set()  # zbiór, bo pole z kilkoma konfliktami ma trafić do wyniku raz
    for cells in groups.values():
        if len(cells) > 1:  # ta sama cyfra co najmniej dwa razy w jednej grupie
            bad.update(cells)
    return sorted(bad)
