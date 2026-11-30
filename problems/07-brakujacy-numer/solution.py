# Brakujący numer — rozwiązanie wzorcowe.
# Złożoność: O(n) czasu i O(1) pamięci.


def missing_number(numbers):
    """Zwraca jedyną liczbę z zakresu od 0 do len(numbers), której brakuje na liście."""
    n = len(numbers)  # na liście jest n liczb, a w zakresie od 0 do n — n + 1
    # Suma 0 + 1 + … + n to n * (n + 1) / 2: liczby z przeciwnych końców dają parami n
    # (0 + n, 1 + (n - 1), …). Iloczyn n * (n + 1) jest zawsze parzysty, więc // jest dokładne.
    expected_total = n * (n + 1) // 2
    # Po odjęciu sumy tego, co jest na liście, zostaje dokładnie brakująca liczba.
    return expected_total - sum(numbers)
