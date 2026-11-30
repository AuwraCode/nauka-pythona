# Iloczyn pozostałych — rozwiązanie wzorcowe.
# Złożoność: O(n) czasu, O(1) pamięci poza listą wyniku.


def products_except_self(numbers):
    """Zwraca listę, w której pozycja i to iloczyn wszystkich liczb poza numbers[i]."""
    n = len(numbers)
    result = [1] * n
    # Przebieg w prawo: result[i] dostaje iloczyn wszystkiego, co stoi na lewo od i.
    left = 1
    for i in range(n):
        result[i] = left
        left *= numbers[i]
    # Przebieg w lewo: domnażamy iloczyn wszystkiego, co stoi na prawo od i.
    # Nigdzie nie dzielimy, więc zera w liście niczego nie psują.
    right = 1
    for i in range(n - 1, -1, -1):
        result[i] *= right
        right *= numbers[i]
    return result
