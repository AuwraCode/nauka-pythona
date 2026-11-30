# Rozwiązanie wzorcowe — cache LRU.
# OrderedDict to słownik z listą dwukierunkową w środku: move_to_end i popitem(last=False)
# działają w O(1), więc get, put, len i in mają czas O(1). keys() kopiuje klucze — O(n).

from collections import OrderedDict


class LRUCache:
    """Cache o ograniczonej pojemności; przy braku miejsca usuwa najdawniej użyty klucz."""

    def __init__(self, capacity):
        if not isinstance(capacity, int):
            raise TypeError(f"capacity musi być liczbą całkowitą, a jest typu {type(capacity).__name__}")
        if capacity < 1:
            raise ValueError(f"capacity musi być większe od zera, a jest {capacity}")
        self.capacity = capacity
        # Kolejność kluczy = kolejność użycia: na początku najdawniej, na końcu najświeżej użyty.
        # Słownik tworzymy w __init__, żeby każdy cache miał własny (a nie wspólny atrybut klasy).
        self._data = OrderedDict()

    def get(self, key, default=None):
        """Zwraca wartość spod klucza i oznacza go jako najświeżej użyty; brak klucza -> default."""
        if key not in self._data:  # nie `self._data.get(key) is None` — None też bywa wartością
            return default
        self._data.move_to_end(key)
        return self._data[key]

    def put(self, key, value):
        """Zapisuje wartość; po przekroczeniu pojemności usuwa najdawniej użyty klucz."""
        self._data[key] = value
        self._data.move_to_end(key)  # nadpisany klucz też staje się najświeżej użyty
        if len(self._data) > self.capacity:
            self._data.popitem(last=False)  # pierwszy = najdawniej użyty

    def __len__(self):
        return len(self._data)

    def __contains__(self, key):
        return key in self._data  # samo sprawdzenie nie zmienia kolejności

    def keys(self):
        """Lista kluczy od najdawniej do najświeżej użytego."""
        return list(self._data)
