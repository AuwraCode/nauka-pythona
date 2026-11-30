# Rozwiązanie wzorcowe — kontakty w pliku JSON.
import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Contact:
    name: str
    phone: str
    tags: set[str] = field(default_factory=set)


def contact_to_dict(contact):
    """Zamienia Contact na słownik, który da się zapisać w JSON-ie."""
    if not isinstance(contact, Contact):
        raise TypeError(f"oczekiwano obiektu Contact, a jest typu {type(contact).__name__}")
    # JSON nie zna zbiorów — zapisujemy posortowaną listę, żeby plik był zawsze taki sam.
    return {"name": contact.name, "phone": contact.phone, "tags": sorted(contact.tags)}


def contact_from_dict(data):
    """Tworzy Contact ze słownika wczytanego z JSON-a."""
    if not isinstance(data, dict):
        raise TypeError(f"oczekiwano słownika, a jest typu {type(data).__name__}")
    missing = [key for key in ("name", "phone") if key not in data]
    if missing:
        raise ValueError(f"w danych kontaktu brakuje kluczy: {', '.join(missing)}")
    # Bierzemy tylko znane klucze — Contact(**data) wywróciłby się na dodatkowym kluczu (np. "email").
    return Contact(name=data["name"], phone=data["phone"], tags=set(data.get("tags", [])))


def save_contacts(path, contacts):
    """Zapisuje listę kontaktów do pliku JSON i zwraca liczbę zapisanych kontaktów."""
    if not isinstance(path, Path):
        raise TypeError(f"path musi być obiektem Path, a jest typu {type(path).__name__}")
    # Najpierw cała konwersja: błąd w danych nie zostawi na dysku połowy pliku.
    data = [contact_to_dict(contact) for contact in contacts]
    path.parent.mkdir(parents=True, exist_ok=True)  # brakujące foldery po drodze
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
    return len(data)


def load_contacts(path):
    """Wczytuje kontakty z pliku JSON; brak pliku oznacza pustą listę kontaktów."""
    if not isinstance(path, Path):
        raise TypeError(f"path musi być obiektem Path, a jest typu {type(path).__name__}")
    if not path.exists():
        return []  # pierwsze uruchomienie programu — jeszcze nic nie zapisano
    with open(path, encoding="utf-8") as file:
        data = json.load(file)  # zły JSON -> json.JSONDecodeError, czyli podklasa ValueError
    if not isinstance(data, list):
        raise ValueError(f"plik powinien zawierać listę kontaktów, a zawiera {type(data).__name__}")
    return [contact_from_dict(item) for item in data]
