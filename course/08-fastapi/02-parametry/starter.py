# Katalog książek — uzupełnij miejsca oznaczone TODO.

from enum import StrEnum
from typing import Annotated, Literal

from fastapi import FastAPI, Path, Query

# Dane katalogu — nie zmieniaj ich. Kolejność: rosnąco po id.
BOOKS = [
    {"id": 1, "title": "Hobbit", "author": "J.R.R. Tolkien", "year": 1937, "genre": "fantasy"},
    {"id": 2, "title": "Wiedźmin: Ostatnie życzenie", "author": "Andrzej Sapkowski", "year": 1993, "genre": "fantasy"},
    {"id": 3, "title": "Solaris", "author": "Stanisław Lem", "year": 1961, "genre": "sci-fi"},
    {"id": 4, "title": "Diuna", "author": "Frank Herbert", "year": 1965, "genre": "sci-fi"},
    {"id": 5, "title": "Morderstwo w Orient Expressie", "author": "Agatha Christie", "year": 1934, "genre": "kryminal"},
    {"id": 6, "title": "Lalka", "author": "Bolesław Prus", "year": 1890, "genre": "klasyka"},
    {"id": 7, "title": "Cyberiada", "author": "Stanisław Lem", "year": 1965, "genre": "sci-fi"},
]


class Genre(StrEnum):
    """Dozwolone gatunki: "fantasy", "sci-fi", "kryminal", "klasyka", "romans" (w tej kolejności)."""

    # TODO: dodaj pięć wartości, np. FANTASY = "fantasy"


def create_app() -> FastAPI:
    """Tworzy nową aplikację katalogu książek.

    GET /books                  -> lista książek; parametry genre, year_from, sort, limit
    GET /books/decade/{decade}  -> książki z danej dekady (decade podzielne przez 10)
    GET /search?q=...           -> wyszukiwanie w tytule i autorze (q: co najmniej 2 znaki)
    """
    app = FastAPI()

    # TODO: dodaj trzy endpointy

    return app
