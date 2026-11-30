# Rozwiązanie wzorcowe — macierz spiralnie.
# Każdą komórkę odwiedzamy raz: spiral_order działa w O(w · k) dla macierzy w × k,
# a spiral_matrix w O(n²).


def spiral_order(matrix):
    """Zwraca elementy macierzy w kolejności spiralnej, zgodnie z ruchem wskazówek zegara."""
    if not isinstance(matrix, list):
        raise TypeError(f"matrix musi być listą, a jest typu {type(matrix).__name__}")
    for row in matrix:
        if not isinstance(row, list):
            raise TypeError(f"każdy wiersz musi być listą, a {row!r} jest typu {type(row).__name__}")
    if any(len(row) != len(matrix[0]) for row in matrix):
        raise ValueError("wszystkie wiersze macierzy muszą mieć tę samą długość")
    result = []
    if not matrix:
        return result
    # Granice jeszcze nieodczytanego prostokąta — po każdym obwodzie zwężają się o 1 z każdej strony.
    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1
    while top <= bottom and left <= right:
        for col in range(left, right + 1):  # górny wiersz w prawo
            result.append(matrix[top][col])
        for row in range(top + 1, bottom + 1):  # prawa kolumna w dół
            result.append(matrix[row][right])
        if top < bottom:  # dolny wiersz w lewo — tylko jeśli to inny wiersz niż górny
            for col in range(right - 1, left - 1, -1):
                result.append(matrix[bottom][col])
        if left < right:  # lewa kolumna w górę — tylko jeśli to inna kolumna niż prawa
            for row in range(bottom - 1, top, -1):
                result.append(matrix[row][left])
        top, bottom, left, right = top + 1, bottom - 1, left + 1, right - 1
    return result


def spiral_matrix(n):
    """Zwraca macierz n × n z liczbami 1..n² wpisanymi spiralnie."""
    if not isinstance(n, int):
        raise TypeError(f"n musi być liczbą całkowitą, a jest typu {type(n).__name__}")
    if n < 0:
        raise ValueError(f"n nie może być ujemne, a jest {n}")
    matrix = [[0] * n for _ in range(n)]  # osobna lista dla każdego wiersza (a nie [[0] * n] * n)
    row, col = 0, 0
    d_row, d_col = 0, 1  # kierunek ruchu: zaczynamy w prawo
    for value in range(1, n * n + 1):
        matrix[row][col] = value
        next_row, next_col = row + d_row, col + d_col
        if not (0 <= next_row < n and 0 <= next_col < n) or matrix[next_row][next_col]:
            # Ściana albo komórka już wypełniona: skręt w prawo, (0, 1) → (1, 0) → (0, -1) → (-1, 0).
            d_row, d_col = d_col, -d_row
            next_row, next_col = row + d_row, col + d_col
        row, col = next_row, next_col
    return matrix
