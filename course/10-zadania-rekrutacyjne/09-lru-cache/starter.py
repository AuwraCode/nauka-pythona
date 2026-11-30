# Zadanie rekrutacyjne: cache LRU — uzupełnij metody oznaczone TODO.


class LRUCache:
    """Cache o ograniczonej pojemności; przy braku miejsca usuwa najdawniej użyty klucz."""

    def __init__(self, capacity):
        """Pusty cache na najwyżej capacity elementów. TypeError / ValueError dla złej pojemności."""
        # TODO
        pass

    def get(self, key, default=None):
        """Zwraca wartość spod klucza (i oznacza go jako najświeżej użyty) albo default."""
        # TODO
        pass

    def put(self, key, value):
        """Zapisuje wartość; po przekroczeniu pojemności usuwa najdawniej użyty klucz."""
        # TODO
        pass

    def __len__(self):
        """Liczba zapisanych elementów: len(cache)."""
        # TODO
        return 0

    def __contains__(self, key):
        """key in cache — bez zmiany kolejności użycia."""
        # TODO
        pass

    def keys(self):
        """Lista kluczy od najdawniej do najświeżej użytego."""
        # TODO
        pass
