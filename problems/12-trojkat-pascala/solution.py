# Trójkąt Pascala — rozwiązanie wzorcowe.
# Złożoność: O(n²) czasu dla pascal_row(n) i O(rows²) dla pascal_triangle(rows) —
# tyle liczb jest w wierszach, które trzeba policzyć.


def next_row(row):
    """Wiersz trójkąta leżący pod wierszem row."""
    # Liczby w środku to sumy sąsiednich par z wiersza wyżej; wiersz długości k ma k - 1 par.
    middle = [row[i] + row[i + 1] for i in range(len(row) - 1)]
    return [1] + middle + [1]


def pascal_row(n):
    """Zwraca wiersz n trójkąta Pascala (licząc od zera)."""
    row = [1]  # wiersz 0
    for _ in range(n):
        row = next_row(row)
    return row


def pascal_triangle(rows):
    """Zwraca listę pierwszych rows wierszy trójkąta Pascala."""
    triangle = []
    row = [1]
    for _ in range(rows):  # dla rows = 0 pętla się nie wykona — zostaje pusta lista
        triangle.append(row)
        # next_row tworzy nową listę, więc wiersze w triangle są od siebie niezależne.
        row = next_row(row)
    return triangle
