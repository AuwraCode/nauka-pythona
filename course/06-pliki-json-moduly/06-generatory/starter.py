# Leniwe przetwarzanie dużego logu — uzupełnij funkcje oznaczone TODO.
# Każda funkcja ma być generatorem: zamiast budować listę, oddawaj elementy przez yield.
from pathlib import Path

LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")


def read_lines(path):
    """Oddaje po kolei niepuste linie pliku, bez białych znaków na końcu.

    Czyta plik leniwie — linia po linii, nigdy całego naraz.
    path inne niż Path -> TypeError, brak pliku -> FileNotFoundError.
    """
    # TODO: with open(...) i for line in file
    pass


def filter_level(lines, level):
    """Oddaje tylko linie logu "DATA GODZINA POZIOM treść" o podanym poziomie.

    Linie z mniej niż trzema polami pomija. level spoza LEVELS -> ValueError,
    level inny niż napis -> TypeError.
    """
    # TODO
    pass


def batched(items, size):
    """Oddaje kolejne listy po size elementów: batched(range(5), 2) -> [0, 1], [2, 3], [4].

    Pobiera z items tylko tyle elementów, ile potrzebuje do następnej paczki.
    size inny niż int -> TypeError, size < 1 -> ValueError.
    """
    # TODO
    pass
