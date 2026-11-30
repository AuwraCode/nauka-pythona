# Szukanie w obróconej liście — rozwiązanie wzorcowe (wyszukiwanie binarne).
# Złożoność: O(log n) czasu, O(1) pamięci — w obu funkcjach.


def find_rotation(numbers):
    """Zwraca indeks najmniejszego elementu obróconej listy (-1 dla pustej listy)."""
    if not numbers:
        return -1
    low, high = 0, len(numbers) - 1
    # Najmniejszy element zawsze leży w przedziale numbers[low:high + 1].
    while low < high:
        middle = (low + high) // 2
        if numbers[middle] > numbers[high]:
            # Między middle a high jest „uskok”, czyli minimum leży na prawo od middle.
            low = middle + 1
        else:
            # Od middle do high liczby rosną: minimum to middle albo coś na lewo od niego.
            high = middle
    return low


def search_rotated(numbers, target):
    """Zwraca indeks target w obróconej liście albo -1, gdy go tam nie ma."""
    if not numbers:
        return -1
    n = len(numbers)
    shift = find_rotation(numbers)
    # Zwykłe wyszukiwanie binarne po „wirtualnie posortowanej” liście:
    # k-ty najmniejszy element leży pod prawdziwym indeksem (shift + k) % n.
    low, high = 0, n - 1
    while low <= high:
        middle = (low + high) // 2
        real = (shift + middle) % n
        if numbers[real] == target:
            return real
        if numbers[real] < target:
            low = middle + 1
        else:
            high = middle - 1
    return -1
