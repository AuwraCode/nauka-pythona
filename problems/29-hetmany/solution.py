# Hetmany — rozwiązanie wzorcowe (nawroty i rekurencja).
# Złożoność: wykładnicza, ale nawroty porzucają każde ustawienie zaraz po pierwszym
# konflikcie, więc przeglądają tylko ułamek z n! permutacji kolumn.


def count_queens(n):
    """Zwraca liczbę ustawień n hetmanów na planszy n × n, w których żaden nie bije innego."""
    columns = set()  # zajęte kolumny
    diagonals = set()  # przekątne „\”: wzdłuż nich row - col się nie zmienia
    anti_diagonals = set()  # przekątne „/”: wzdłuż nich row + col się nie zmienia

    def place(row):
        # Na ile sposobów da się dokończyć ustawienie od wiersza row w dół?
        if row == n:
            return 1  # wszystkie hetmany stoją — jedno pełne ustawienie
        total = 0
        for col in range(n):
            if col in columns or row - col in diagonals or row + col in anti_diagonals:
                continue  # to pole jest bite
            columns.add(col)
            diagonals.add(row - col)
            anti_diagonals.add(row + col)
            total += place(row + 1)
            # Nawrót: zdejmujemy hetmana, żeby sprawdzić kolejną kolumnę.
            columns.remove(col)
            diagonals.remove(row - col)
            anti_diagonals.remove(row + col)
        return total

    return place(0)


def first_solution(n):
    """Zwraca najmniejsze leksykograficznie ustawienie hetmanów albo None, gdy go nie ma."""
    queens = []  # queens[row] = kolumna hetmana w wierszu row

    def is_safe(col):
        # Czy hetman w następnym wierszu (len(queens)) i kolumnie col jest bezpieczny?
        row = len(queens)
        for placed_row, placed_col in enumerate(queens):
            # Ta sama kolumna albo przekątna: różnica kolumn równa różnicy wierszy.
            if placed_col == col or abs(placed_col - col) == row - placed_row:
                return False
        return True

    def place():
        if len(queens) == n:
            return True  # pełne ustawienie
        # Kolumny od lewej: pierwsze znalezione ustawienie jest najmniejsze leksykograficznie.
        for col in range(n):
            if is_safe(col):
                queens.append(col)
                if place():
                    return True  # znalezione — nie szukamy dalej
                queens.pop()  # nawrót
        return False

    return queens if place() else None
