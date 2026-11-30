# Kontakty w pliku JSON — uzupełnij funkcje oznaczone TODO.
# Klasa Contact jest gotowa — nie zmieniaj jej.
import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Contact:
    name: str
    phone: str
    tags: set[str] = field(default_factory=set)


def contact_to_dict(contact):
    """Zamienia Contact na słownik gotowy do zapisu w JSON-ie.

    Contact("Jan", "1", {"b", "a"}) -> {"name": "Jan", "phone": "1", "tags": ["a", "b"]}
    contact inny niż Contact -> TypeError.
    """
    # TODO: zbiór tagów zamień na posortowaną listę
    pass


def contact_from_dict(data):
    """Tworzy Contact ze słownika wczytanego z JSON-a.

    Brak klucza "tags" -> pusty zbiór, nieznane klucze pomiń.
    Brak "name" albo "phone" -> ValueError, data inne niż dict -> TypeError.
    """
    # TODO
    pass


def save_contacts(path, contacts):
    """Zapisuje listę kontaktów do pliku JSON (ensure_ascii=False, indent=2) i zwraca ich liczbę.

    Tworzy brakujące foldery. Najpierw zamień wszystkie kontakty na słowniki, potem otwórz plik.
    """
    # TODO
    pass


def load_contacts(path):
    """Wczytuje listę kontaktów z pliku JSON.

    Brak pliku -> []. Niepoprawny JSON albo coś innego niż lista -> ValueError.
    """
    # TODO
    pass
