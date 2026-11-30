# Moduł collections — uzupełnij funkcje oznaczone TODO.

from collections import Counter, defaultdict, deque, namedtuple

# TODO: zdefiniuj tu (na poziomie modułu) namedtuple Stats z polami minimum, maximum, mean.


def missing_tiles(word, tiles):
    """Zwraca słownik: litera -> ile płytek z tą literą brakuje do ułożenia word.

    missing_tiles("banan", "nab") -> {"a": 1, "n": 1}
    Bez względu na wielkość liter, spacje pomija. TypeError, jeśli argument nie jest napisem.
    """
    # TODO: Counter i odejmowanie
    pass


def index_words(lines):
    """Zwraca ZWYKŁY słownik: słowo -> rosnąca lista numerów linii (od 1), w których występuje.

    index_words(["Ala ma kota", "kot ma Alę"]) -> {"ala": [1], "ma": [1, 2], "kota": [1], "kot": [2], "alę": [2]}
    TypeError, jeśli lines nie jest listą napisów.
    """
    # TODO: defaultdict
    pass


def moving_average(values, window):
    """Zwraca listę średnich z każdych window kolejnych wartości.

    moving_average([1, 2, 3, 4, 5], 3) -> [2.0, 3.0, 4.0]
    ValueError dla window < 1, TypeError dla złych typów.
    """
    # TODO: deque(maxlen=window)
    pass


def summarize(values):
    """Zwraca Stats(minimum, maximum, mean) dla niepustej listy liczb.

    summarize([3, 1, 2]) -> Stats(minimum=1, maximum=3, mean=2.0)
    ValueError dla pustej listy, TypeError, jeśli values nie jest listą.
    """
    # TODO
    pass
