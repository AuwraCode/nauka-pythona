# Rozwiązanie wzorcowe — leniwe przetwarzanie dużego logu generatorami.
from pathlib import Path

LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")


def read_lines(path):
    """Oddaje kolejne niepuste linie pliku bez białych znaków na końcu, czytając plik leniwie."""
    if not isinstance(path, Path):
        raise TypeError(f"path musi być obiektem Path, a jest typu {type(path).__name__}")
    with open(path, encoding="utf-8") as file:
        for line in file:  # pętla po pliku czyta go kawałkami — nigdy całego naraz
            line = line.rstrip()
            if line:
                yield line  # tu generator się zatrzymuje, aż ktoś poprosi o kolejną linię
    # Plik zamyka się, gdy pętla dojdzie do końca (albo gdy generator zostanie porzucony).


def filter_level(lines, level):
    """Oddaje tylko te linie logu, których trzecie pole (poziom) jest równe level."""
    if not isinstance(level, str):
        raise TypeError(f"level musi być napisem, a jest typu {type(level).__name__}")
    if level not in LEVELS:
        raise ValueError(f"nieznany poziom {level!r}, dozwolone: {', '.join(LEVELS)}")
    for line in lines:  # pobiera linie po jednej — dokładnie tyle, ile trzeba
        parts = line.split(maxsplit=3)  # data, godzina, poziom, treść
        if len(parts) >= 3 and parts[2] == level:
            yield line


def batched(items, size):
    """Oddaje kolejne listy po size elementów; ostatnia może być krótsza."""
    if not isinstance(size, int):
        raise TypeError(f"size musi być typu int, a jest typu {type(size).__name__}")
    if size < 1:
        raise ValueError("size musi być co najmniej 1")
    batch = []
    for item in items:
        batch.append(item)
        if len(batch) == size:  # sprawdzamy PO dodaniu — nie pobieramy elementu na zapas
            yield batch
            batch = []  # nowa lista, a nie clear() — oddana paczka nie może się zmienić
    if batch:  # resztka po pętli — inaczej ostatnia, niepełna paczka by zginęła
        yield batch
