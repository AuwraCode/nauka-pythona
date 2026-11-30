# Schody — rozwiązanie wzorcowe.
# Złożoność: O(n) czasu, O(1) pamięci.


def count_ways(n):
    """Zwraca liczbę sposobów wejścia na n stopni, gdy jeden krok to 1 albo 2 stopnie."""
    # Na stopień k wchodzi się z k - 1 (krok o 1) albo z k - 2 (krok o 2), więc
    # ways(k) = ways(k - 1) + ways(k - 2). Wystarczy pamiętać dwa ostatnie wyniki.
    previous, current = 1, 1  # ways(0) i ways(1)
    for _ in range(n - 1):
        previous, current = current, previous + current
    return current
