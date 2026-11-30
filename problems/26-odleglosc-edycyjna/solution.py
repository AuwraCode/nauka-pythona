# Odległość edycyjna — rozwiązanie wzorcowe.
# Złożoność: edit_distance — O(n·m) czasu i pamięci (n, m — długości napisów);
# closest_word — O(k·n·m) dla k słów w słowniku.


def edit_distance(first, second):
    """Zwraca najmniejszą liczbę wstawień, usunięć i zamian znaków, które zmieniają first w second."""
    rows, cols = len(first) + 1, len(second) + 1
    # d[i][j] — odległość między first[:i] a second[:j]. Każdy wiersz to osobna lista
    # (comprehension), a nie [[0] * cols] * rows — tam wszystkie wiersze byłyby jedną listą.
    d = [[0] * cols for _ in range(rows)]
    for i in range(rows):
        d[i][0] = i  # first[:i] -> "": i usunięć
    for j in range(cols):
        d[0][j] = j  # "" -> second[:j]: j wstawień
    for i in range(1, rows):
        for j in range(1, cols):
            if first[i - 1] == second[j - 1]:
                d[i][j] = d[i - 1][j - 1]  # ostatnie znaki pasują — nic do zrobienia
            else:
                d[i][j] = 1 + min(
                    d[i - 1][j],  # usunięcie first[i - 1]
                    d[i][j - 1],  # wstawienie second[j - 1]
                    d[i - 1][j - 1],  # zamiana first[i - 1] na second[j - 1]
                )
    return d[-1][-1]


def closest_word(word, dictionary):
    """Zwraca słowo z dictionary najbliższe word; przy remisie pierwsze alfabetycznie."""
    best = None  # krotka (odległość, słowo) najlepszego dotąd kandydata
    for candidate in dictionary:
        key = (edit_distance(word, candidate), candidate)
        # Krotki porównują się po kolei: najpierw odległość, a przy remisie alfabet.
        if best is None or key < best:
            best = key
    return None if best is None else best[1]
