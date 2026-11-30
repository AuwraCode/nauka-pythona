# Rozwiązanie wzorcowe — porządki w folderze (pathlib).
from pathlib import Path


def check_folder(folder):
    """Zgłasza błąd, jeśli folder nie jest istniejącym katalogiem."""
    if not isinstance(folder, Path):
        raise TypeError(f"folder musi być obiektem Path, a jest typu {type(folder).__name__}")
    if not folder.exists():
        raise FileNotFoundError(f"nie ma folderu {folder}")
    if not folder.is_dir():
        raise NotADirectoryError(f"{folder} to plik, a nie folder")


def list_files(folder, suffix=None):
    """Zwraca posortowane nazwy plików leżących bezpośrednio w folderze."""
    check_folder(folder)
    if suffix is not None and not isinstance(suffix, str):
        raise TypeError(f"suffix musi być napisem albo None, a jest typu {type(suffix).__name__}")
    if suffix is not None and not suffix.startswith("."):
        raise ValueError(f"rozszerzenie musi zaczynać się od kropki, np. '.{suffix}'")

    names = []
    for path in folder.iterdir():
        if not path.is_file():  # podfoldery pomijamy
            continue
        # lower() po obu stronach: "ZDJECIE.JPG" pasuje do ".jpg"
        if suffix is None or path.suffix.lower() == suffix.lower():
            names.append(path.name)
    return sorted(names)  # kolejność z iterdir() zależy od systemu plików


def find_files(folder, pattern):
    """Zwraca posortowane ścieżki względne plików pasujących do wzorca — także w podfolderach."""
    check_folder(folder)
    # rglob przeszukuje wszystkie podfoldery; dla wzorca, który nie jest napisem, sam zgłosi TypeError.
    # Do wzorca pasują też foldery (np. "kopia.txt"), więc zostawiamy tylko pliki.
    found = [path.relative_to(folder) for path in folder.rglob(pattern) if path.is_file()]
    return sorted(found)


def count_by_suffix(folder):
    """Zlicza pliki (także w podfolderach) według rozszerzenia zapisanego małymi literami."""
    check_folder(folder)
    counts = {}
    for path in folder.rglob("*"):
        if path.is_file():
            key = path.suffix.lower()  # "" dla plików bez rozszerzenia, także dla ".gitignore"
            counts[key] = counts.get(key, 0) + 1
    return counts
