# Rozwiązanie wzorcowe — wyszukiwanie binarne.
# Każda pętla połowi przeszukiwany zakres, więc wszystkie funkcje działają w czasie O(log n)
# i pamięci O(1).


def _check_list(items):
    if not isinstance(items, list):
        raise TypeError(f"items musi być listą, a jest typu {type(items).__name__}")


def _first_not_less(items, target):
    """Pierwszy indeks elementu >= target (len(items), gdy takiego nie ma)."""
    low, high = 0, len(items)  # szukany indeks leży zawsze w przedziale [low, high]
    while low < high:
        middle = (low + high) // 2
        if items[middle] < target:
            low = middle + 1  # middle i wszystko na lewo od niego jest za małe
        else:
            high = middle  # middle może być szukanym indeksem, więc go nie odrzucamy
    return low


def _first_greater(items, target):
    """Pierwszy indeks elementu > target (len(items), gdy takiego nie ma)."""
    low, high = 0, len(items)
    while low < high:
        middle = (low + high) // 2
        if items[middle] <= target:  # jedyna różnica: równe też odrzucamy w lewo
            low = middle + 1
        else:
            high = middle
    return low


def binary_search(items, target):
    """Indeks pierwszego wystąpienia target w posortowanej liście albo -1."""
    _check_list(items)
    index = _first_not_less(items, target)
    if index < len(items) and items[index] == target:
        return index
    return -1


def insert_position(items, target):
    """Indeks, pod który trzeba wstawić target, żeby lista została posortowana."""
    _check_list(items)
    return _first_not_less(items, target)


def count_occurrences(items, target):
    """Liczba wystąpień target w posortowanej liście."""
    _check_list(items)
    # Wszystkie wystąpienia leżą obok siebie: od pierwszego >= target do pierwszego > target.
    return _first_greater(items, target) - _first_not_less(items, target)
