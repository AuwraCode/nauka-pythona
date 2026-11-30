# Rozwiązanie wzorcowe — listy: metody, wycinki i kopie.


def rotate(items, k):
    """Zwraca nową listę przesuniętą o k pozycji w lewo."""
    # Bez sprawdzenia napis "abc" przeszedłby po cichu, bo wycinki działają też na napisach.
    if not isinstance(items, list):
        raise TypeError(f"items musi być listą, a jest typu {type(items).__name__}")
    if not isinstance(k, int):
        raise TypeError(f"k musi być typu int, a jest typu {type(k).__name__}")
    if not items:
        return []  # dla pustej listy k % 0 dałoby ZeroDivisionError
    k = k % len(items)  # 7 przy 5 elementach to 2; -1 to 4, czyli o jedno w prawo
    return items[k:] + items[:k]  # wycinki i + zawsze tworzą nową listę


def chunk(items, size):
    """Dzieli listę na kolejne kawałki po size elementów."""
    if not isinstance(items, list):
        raise TypeError(f"items musi być listą, a jest typu {type(items).__name__}")
    if not isinstance(size, int):
        raise TypeError(f"size musi być typu int, a jest typu {type(size).__name__}")
    if size < 1:
        raise ValueError("size musi być co najmniej 1")
    result = []
    for start in range(0, len(items), size):  # 0, size, 2 * size, ...
        result.append(items[start:start + size])  # ostatni wycinek może być krótszy
    return result


def move_item(items, source, target):
    """Zwraca nową listę, w której element spod indeksu source stoi pod indeksem target."""
    if not isinstance(items, list):
        raise TypeError(f"items musi być listą, a jest typu {type(items).__name__}")
    # pop() przyjąłby ujemny indeks, a insert() nie zgłasza błędu nigdy — trzeba sprawdzić samemu.
    if not 0 <= source < len(items) or not 0 <= target < len(items):
        raise IndexError(f"indeksy muszą być z zakresu 0–{len(items) - 1}")
    result = items.copy()  # pracujemy na kopii — lista wejściowa zostaje bez zmian
    value = result.pop(source)
    result.insert(target, value)
    return result


def remove_all(items, value):
    """Usuwa z listy (w miejscu) wszystkie wystąpienia value i zwraca ich liczbę."""
    # Napis nie ma metody remove — bez sprawdzenia poleciałby AttributeError.
    if not isinstance(items, list):
        raise TypeError(f"items musi być listą, a jest typu {type(items).__name__}")
    removed = 0
    while value in items:  # remove() usuwa tylko pierwsze wystąpienie
        items.remove(value)
        removed += 1
    return removed
