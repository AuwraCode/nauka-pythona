# Książka adresowa (CRUD w pamięci) — uzupełnij miejsca oznaczone TODO.

from itertools import count

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+$"  # coś@coś, bez spacji


# Te dwa modele są gotowe.
class ContactIn(BaseModel):
    """Dane nowego kontaktu."""

    name: str = Field(min_length=1, max_length=50)
    email: str = Field(pattern=EMAIL_PATTERN)
    favorite: bool = False


class Contact(BaseModel):
    """Kontakt w odpowiedziach API."""

    id: int
    name: str
    email: str
    favorite: bool


class ContactUpdate(BaseModel):
    """Częściowa zmiana kontaktu (PATCH): name, email i favorite — każde opcjonalne, domyślnie None,
    z tymi samymi regułami co w ContactIn."""

    # TODO: trzy opcjonalne pola


def create_app() -> FastAPI:
    """Tworzy nową aplikację książki adresowej.

    POST   /contacts               -> 201; zajęty e-mail -> 409
    GET    /contacts               -> lista, opcjonalnie ?favorite=true/false
    GET    /contacts/{contact_id}  -> 200 albo 404
    PATCH  /contacts/{contact_id}  -> 200 (zmienia tylko przysłane pola), 404 albo 409
    DELETE /contacts/{contact_id}  -> 204 albo 404
    """
    app = FastAPI()
    contacts: dict[int, dict] = {}  # id -> {"id": ..., "name": ..., "email": ..., "favorite": ...}
    ids = count(1)

    # TODO: funkcje pomocnicze (szukanie kontaktu, sprawdzanie e-maila) i pięć endpointów

    return app
