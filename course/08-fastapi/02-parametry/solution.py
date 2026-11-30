# Rozwiązanie wzorcowe — katalog książek.

from enum import StrEnum
from typing import Annotated, Literal

from fastapi import FastAPI, Path, Query

# Dane katalogu — endpointy je czytają, ale nigdy nie zmieniają. Kolejność: rosnąco po id.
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
    """Dozwolone gatunki — FastAPI odrzuci każdą inną wartość kodem 422."""

    FANTASY = "fantasy"
    SCI_FI = "sci-fi"
    CRIME = "kryminal"
    CLASSIC = "klasyka"
    ROMANCE = "romans"  # w katalogu nie ma jeszcze żadnego romansu


def create_app() -> FastAPI:
    """Tworzy nową aplikację katalogu książek."""
    app = FastAPI()

    @app.get("/books")
    def list_books(
        genre: Genre | None = None,
        year_from: int | None = None,
        sort: Literal["id", "title", "year"] = "id",
        limit: Annotated[int, Query(ge=1, le=20)] = 5,
    ) -> list[dict]:
        # Kolejność ma znaczenie: najpierw filtry, potem sortowanie, na końcu limit.
        books = BOOKS
        if genre is not None:  # None = parametru nie podano, więc nie filtrujemy
            books = [book for book in books if book["genre"] == genre]
        if year_from is not None:
            books = [book for book in books if book["year"] >= year_from]
        # sorted() jest stabilne: przy remisie (np. ten sam rok) zostaje kolejność według id.
        books = sorted(books, key=lambda book: book[sort])
        return books[:limit]

    @app.get("/books/decade/{decade}")
    def books_from_decade(decade: Annotated[int, Path(multiple_of=10)]) -> list[dict]:
        # Dekada 1960 to lata 1960–1969.
        return [book for book in BOOKS if decade <= book["year"] < decade + 10]

    @app.get("/search")
    def search(q: Annotated[str, Query(min_length=2)]) -> list[dict]:
        phrase = q.lower()
        return [
            book
            for book in BOOKS
            if phrase in book["title"].lower() or phrase in book["author"].lower()
        ]

    return app
