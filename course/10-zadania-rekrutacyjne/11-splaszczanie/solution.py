# Rozwiązanie wzorcowe — spłaszczanie struktur.
# Każdy element (albo klucz) odwiedzamy raz, więc obie funkcje działają w czasie O(n),
# gdzie n to łączna liczba elementów na wszystkich poziomach zagnieżdżenia.
# Rekurencja schodzi tak głęboko jak zagnieżdżenie (domyślny limit Pythona to ok. 1000 poziomów).


def flatten_list(items):
    """Zwraca nową, płaską listę elementów z dowolnie zagnieżdżonych list."""
    if not isinstance(items, list):
        raise TypeError(f"items musi być listą, a jest typu {type(items).__name__}")
    flat = []
    _collect(items, flat)
    return flat


def _collect(items, flat):
    """Dopisuje do flat elementy z items, schodząc rekurencyjnie do podlist."""
    for item in items:
        if isinstance(item, list):  # tylko listy — krotka czy napis to pojedynczy element
            _collect(item, flat)
        else:
            flat.append(item)


def flatten_dict(data, sep="."):
    """Zwraca nowy słownik bez zagnieżdżeń: {"a": {"b": 1}} -> {"a.b": 1}."""
    if not isinstance(data, dict):
        raise TypeError(f"data musi być słownikiem, a jest typu {type(data).__name__}")
    flat = {}
    _flatten_into(data, None, sep, flat)
    return flat


def _flatten_into(data, prefix, sep, flat):
    """Dopisuje do flat pary z data; prefix to klucz rodzica (None na najwyższym poziomie)."""
    for key, value in data.items():
        full_key = key if prefix is None else f"{prefix}{sep}{key}"
        if isinstance(value, dict):
            _flatten_into(value, full_key, sep, flat)  # pusty słownik nie doda żadnego klucza
        elif full_key in flat:
            # Np. {"a.b": 1, "a": {"b": 2}} — dwie różne ścieżki dają ten sam klucz.
            raise ValueError(f"konflikt kluczy po spłaszczeniu: {full_key!r}")
        else:
            flat[full_key] = value
