# Listy: metody, wycinki i kopie — uzupełnij funkcje oznaczone TODO.


def rotate(items, k):
    """Zwraca NOWĄ listę przesuniętą o k pozycji w lewo.

    rotate([1, 2, 3, 4, 5], 2) -> [3, 4, 5, 1, 2]
    TypeError, jeśli items nie jest listą albo k nie jest typu int.
    """
    # TODO: przydadzą się % i dwa wycinki
    pass


def chunk(items, size):
    """Dzieli listę na kolejne kawałki po size elementów (ostatni może być krótszy).

    chunk([1, 2, 3, 4, 5], 2) -> [[1, 2], [3, 4], [5]]
    ValueError dla size < 1, TypeError dla złych typów.
    """
    # TODO
    pass


def move_item(items, source, target):
    """Zwraca NOWĄ listę, w której element spod indeksu source stoi pod indeksem target.

    move_item(["a", "b", "c", "d"], 0, 2) -> ["b", "c", "a", "d"]
    IndexError dla indeksu spoza zakresu 0..len(items) - 1, TypeError, jeśli items nie jest listą.
    """
    # TODO
    pass


def remove_all(items, value):
    """Usuwa z listy items (W MIEJSCU) wszystkie wystąpienia value i zwraca, ile ich usunięto.

    numbers = [1, 2, 1, 3, 1]; remove_all(numbers, 1) -> 3, a numbers to teraz [2, 3]
    TypeError, jeśli items nie jest listą.
    """
    # TODO
    pass
