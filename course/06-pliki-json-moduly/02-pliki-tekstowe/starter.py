# Notatki w pliku tekstowym — uzupełnij funkcje oznaczone TODO.
# Pamiętaj o encoding="utf-8" przy każdym otwarciu pliku.
from pathlib import Path


def check_path(path):
    """Funkcja pomocnicza: zgłasza TypeError, jeśli path nie jest obiektem Path."""
    # TODO
    pass


def check_note(note):
    """Funkcja pomocnicza: zgłasza błąd, jeśli notatki nie da się zapisać w jednej linii.

    TypeError — note nie jest napisem,
    ValueError — note zawiera "\\n" albo jest pusta (same spacje też się liczą jako pusta).
    """
    # TODO
    pass


def save_notes(path, notes):
    """Zapisuje listę notatek do pliku, każdą w osobnej linii, nadpisując plik.

    save_notes(path, ["kupić mleko", "zadzwonić"]) -> 2, plik: "kupić mleko\\nzadzwonić\\n"
    Złe dane -> błąd, a plik zostaje bez zmian. notes inne niż lista -> TypeError.
    """
    # TODO: najpierw sprawdź wszystkie notatki, dopiero potem otwórz plik w trybie "w"
    pass


def load_notes(path):
    """Zwraca listę notatek z pliku: bez białych znaków na brzegach, bez pustych linii.

    Brak pliku -> FileNotFoundError.
    """
    # TODO
    pass


def add_note(path, note):
    """Dopisuje notatkę na końcu pliku (tworzy plik, jeśli go nie ma).

    Jeśli plik nie kończy się znakiem "\\n", najpierw go dopisz, żeby notatki się nie skleiły.
    """
    # TODO: tryb "a"
    pass


def search_notes(path, phrase):
    """Zwraca listę krotek (numer_linii, notatka) dla notatek zawierających frazę.

    Wielkość liter nie ma znaczenia, linie numerujemy od 1 (puste też dostają numer).
    Pusta fraza -> ValueError, fraza inna niż napis -> TypeError.
    """
    # TODO: przyda się enumerate(file, start=1)
    pass
