# Porządki w folderze — uzupełnij funkcje oznaczone TODO.
from pathlib import Path


def check_folder(folder):
    """Funkcja pomocnicza: zgłasza błąd, jeśli folder nie jest istniejącym katalogiem.

    TypeError — folder nie jest obiektem Path,
    FileNotFoundError — folder nie istnieje,
    NotADirectoryError — pod tą ścieżką jest plik.
    Wywołaj ją na początku każdej z trzech funkcji poniżej.
    """
    # TODO
    pass


def list_files(folder, suffix=None):
    """Zwraca posortowane nazwy plików leżących bezpośrednio w folderze (bez podfolderów).

    list_files(folder, ".txt") -> ["notatki.txt", "plan.txt"]
    Rozszerzenie porównuj bez względu na wielkość liter.
    suffix bez kropki na początku -> ValueError, suffix inny niż napis i None -> TypeError.
    """
    # TODO: check_folder, potem iterdir() i is_file()
    pass


def find_files(folder, pattern):
    """Zwraca posortowaną listę ścieżek (Path) względem folderu dla plików pasujących do wzorca.

    Szuka także w podfolderach: find_files(folder, "*.jpg") -> [Path("zdjecia", "las.jpg"), ...]
    """
    # TODO: rglob(), is_file() i relative_to()
    pass


def count_by_suffix(folder):
    """Zlicza pliki (także w podfolderach) według rozszerzenia zapisanego małymi literami.

    count_by_suffix(folder) -> {".txt": 2, ".jpg": 1, "": 1}  ("" = brak rozszerzenia)
    """
    # TODO
    pass
