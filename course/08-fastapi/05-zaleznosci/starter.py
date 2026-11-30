# Tablica ogłoszeń z zależnościami — uzupełnij miejsca oznaczone TODO.

from datetime import date
from itertools import count
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Query, status
from pydantic import BaseModel, Field


# Modele są gotowe — nie musisz ich zmieniać.
class Settings(BaseModel):
    """Ustawienia aplikacji."""

    api_key: str = "tajny-klucz"


class Page(BaseModel):
    """Parametry stronicowania."""

    limit: int
    offset: int


class AnnouncementIn(BaseModel):
    """Treść nowego ogłoszenia."""

    title: str = Field(min_length=1, max_length=100)
    starts: date
    ends: date


class Announcement(BaseModel):
    """Ogłoszenie zapisane na tablicy."""

    id: int
    title: str
    starts: date
    ends: date


# Zależności — zdefiniowane poza create_app, żeby testy mogły je podmienić.


def get_settings() -> Settings:
    """Zwraca ustawienia aplikacji: Settings()."""
    # TODO
    pass


def get_today() -> date:
    """Zwraca dzisiejszą datę."""
    # TODO
    pass


def require_api_key(
    settings: Annotated[Settings, Depends(get_settings)],
    x_api_key: Annotated[str | None, Header()] = None,  # nagłówek X-API-Key
) -> None:
    """Przepuszcza żądanie tylko z poprawnym kluczem.

    Brak nagłówka -> HTTPException 401 "Brak klucza API".
    Klucz inny niż settings.api_key -> HTTPException 403 "Nieprawidłowy klucz API".
    """
    # TODO
    pass


def pagination() -> Page:
    """Odczytuje ?limit= (1–50, domyślnie 10) i ?offset= (co najmniej 0, domyślnie 0).

    pagination() -> Page(limit=10, offset=0)
    pagination(limit=5, offset=10) -> Page(limit=5, offset=10)
    """
    # TODO: dodaj parametry limit i offset (Annotated + Query) i zwróć Page
    pass


def create_app() -> FastAPI:
    """Tworzy nową aplikację tablicy ogłoszeń.

    POST /announcements         -> 201, tylko z poprawnym kluczem (zależność require_api_key)
    GET  /announcements         -> wszystkie ogłoszenia, stronicowane (zależność pagination)
    GET  /announcements/active  -> ogłoszenia aktywne dziś (get_today), stronicowane
    """
    app = FastAPI()
    announcements: list[dict] = []
    ids = count(1)

    # TODO: trzy endpointy korzystające z zależności przez Depends

    return app
