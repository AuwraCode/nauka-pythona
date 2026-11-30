# Rozwiązanie wzorcowe — notatki w pliku tekstowym.
from pathlib import Path


def check_path(path):
    """Zgłasza TypeError, jeśli path nie jest obiektem Path."""
    if not isinstance(path, Path):
        raise TypeError(f"path musi być obiektem Path, a jest typu {type(path).__name__}")


def check_note(note):
    """Zgłasza błąd, jeśli notatki nie da się zapisać w jednej linii pliku."""
    if not isinstance(note, str):
        raise TypeError(f"notatka musi być napisem, a jest typu {type(note).__name__}")
    if "\n" in note:
        raise ValueError("notatka nie może zawierać znaku nowej linii")
    if not note.strip():
        raise ValueError("notatka nie może być pusta")


def save_notes(path, notes):
    """Zapisuje notatki do pliku (każdą w osobnej linii), nadpisując go. Zwraca liczbę notatek."""
    check_path(path)
    if not isinstance(notes, list):
        raise TypeError(f"notes musi być listą, a jest typu {type(notes).__name__}")
    # Sprawdzamy wszystko PRZED otwarciem pliku: tryb "w" czyści plik już w chwili otwarcia,
    # więc błąd w połowie zapisu zostawiłby użytkownika bez starych notatek.
    for note in notes:
        check_note(note)
    with open(path, "w", encoding="utf-8") as file:
        for note in notes:
            file.write(note + "\n")  # write nie dodaje końca linii sam
    return len(notes)


def load_notes(path):
    """Zwraca listę notatek z pliku — bez białych znaków na brzegach i bez pustych linii."""
    check_path(path)
    notes = []
    with open(path, encoding="utf-8") as file:  # brak pliku -> FileNotFoundError z open()
        for line in file:
            text = line.strip()  # usuwa też "\n" z końca linii
            if text:
                notes.append(text)
    return notes


def add_note(path, note):
    """Dopisuje notatkę na końcu pliku; tworzy plik, jeśli go nie ma."""
    check_path(path)
    check_note(note)  # przed open(), żeby zła notatka nie utworzyła pustego pliku
    needs_newline = False
    if path.exists():
        content = path.read_text(encoding="utf-8")
        # Plik edytowany ręcznie mógł nie kończyć się "\n" — wtedy nowa notatka
        # skleiłaby się z ostatnią linią.
        needs_newline = content != "" and not content.endswith("\n")
    with open(path, "a", encoding="utf-8") as file:
        if needs_newline:
            file.write("\n")
        file.write(note + "\n")


def search_notes(path, phrase):
    """Zwraca listę krotek (numer_linii, notatka) dla notatek zawierających frazę (bez względu na wielkość liter)."""
    check_path(path)
    if not isinstance(phrase, str):
        raise TypeError(f"phrase musi być napisem, a jest typu {type(phrase).__name__}")
    if not phrase.strip():
        raise ValueError("phrase nie może być pusta")
    wanted = phrase.lower()
    found = []
    with open(path, encoding="utf-8") as file:
        # start=1, bo w edytorach linie numeruje się od 1; puste linie też dostają numer
        for number, line in enumerate(file, start=1):
            text = line.strip()
            if text and wanted in text.lower():
                found.append((number, text))
    return found
