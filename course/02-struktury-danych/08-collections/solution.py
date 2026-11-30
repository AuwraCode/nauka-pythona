# Rozwiązanie wzorcowe — moduł collections.

from collections import Counter, defaultdict, deque, namedtuple

# Typ zdefiniowany raz, na poziomie modułu — każde wywołanie summarize zwraca obiekt tego samego typu.
Stats = namedtuple("Stats", ["minimum", "maximum", "mean"])


def missing_tiles(word, tiles):
    """Zwraca słownik: litera -> ile płytek z tą literą brakuje do ułożenia word."""
    if not isinstance(word, str) or not isinstance(tiles, str):
        raise TypeError("word i tiles muszą być napisami")
    needed = Counter(word.lower().replace(" ", ""))
    available = Counter(tiles.lower().replace(" ", ""))
    # Odejmowanie Counterów zostawia tylko dodatnie liczby — dokładnie to, czego brakuje.
    return dict(needed - available)


def index_words(lines):
    """Zwraca zwykły słownik: słowo -> rosnąca lista numerów linii (od 1), w których występuje."""
    if not isinstance(lines, list) or not all(isinstance(line, str) for line in lines):
        raise TypeError("lines musi być listą napisów")
    index = defaultdict(set)  # nowe słowo dostaje pusty zbiór; zbiór pilnuje „raz na linię”
    for number, line in enumerate(lines, start=1):
        for word in line.lower().split():
            index[word].add(number)
    # Zwykły dict na zewnątrz: odczyt brakującego słowa ma dawać KeyError, a nie tworzyć klucz.
    return {word: sorted(numbers) for word, numbers in index.items()}


def moving_average(values, window):
    """Zwraca listę średnich z każdych window kolejnych wartości."""
    if not isinstance(values, list):
        raise TypeError(f"values musi być listą, a jest typu {type(values).__name__}")
    if not isinstance(window, int):
        raise TypeError(f"window musi być typu int, a jest typu {type(window).__name__}")
    if window < 1:
        raise ValueError("window musi być co najmniej 1")
    last = deque(maxlen=window)  # po zapełnieniu append sam wyrzuca najstarszą wartość
    result = []
    for value in values:
        last.append(value)
        if len(last) == window:  # średnie liczymy tylko z pełnych okien
            result.append(sum(last) / window)
    return result


def summarize(values):
    """Zwraca Stats(minimum, maximum, mean) dla niepustej listy liczb."""
    if not isinstance(values, list):
        raise TypeError(f"values musi być listą, a jest typu {type(values).__name__}")
    if not values:
        raise ValueError("pusta lista nie ma minimum ani średniej")
    return Stats(min(values), max(values), sum(values) / len(values))
