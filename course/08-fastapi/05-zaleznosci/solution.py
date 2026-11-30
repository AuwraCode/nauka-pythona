# Rozwiązanie wzorcowe — tablica ogłoszeń z zależnościami.

from datetime import date
from itertools import count
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Query, status
from pydantic import BaseModel, Field


class Settings(BaseModel):
    """Ustawienia aplikacji — w testach podmieniane przez app.dependency_overrides."""

    api_key: str = "tajny-klucz"


class Page(BaseModel):
    """Parametry stronicowania wspólne dla kilku endpointów."""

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


# Zależności są zdefiniowane poza create_app: testy podmieniają je po tożsamości funkcji,
# np. app.dependency_overrides[get_today] = lambda: date(2025, 3, 15).


def get_settings() -> Settings:
    """Zwraca ustawienia aplikacji."""
    return Settings()


def get_today() -> date:
    """Zwraca dzisiejszą datę — dzięki zależności test może „przestawić kalendarz”."""
    return date.today()


def require_api_key(
    settings: Annotated[Settings, Depends(get_settings)],
    x_api_key: Annotated[str | None, Header()] = None,  # nagłówek X-API-Key
) -> None:
    """Przepuszcza żądanie tylko z poprawnym kluczem API."""
    if x_api_key is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Brak klucza API")
    if x_api_key != settings.api_key:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Nieprawidłowy klucz API")


def pagination(
    limit: Annotated[int, Query(ge=1, le=50)] = 10,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> Page:
    """Odczytuje ?limit= i ?offset= — ta sama walidacja w każdym endpoincie, który jej użyje."""
    return Page(limit=limit, offset=offset)


def create_app() -> FastAPI:
    """Tworzy nową aplikację tablicy ogłoszeń."""
    app = FastAPI()
    announcements: list[dict] = []
    ids = count(1)

    @app.post(
        "/announcements",
        status_code=status.HTTP_201_CREATED,
        response_model=Announcement,
        dependencies=[Depends(require_api_key)],  # wynik nie jest potrzebny — liczy się, że nie zgłosi błędu
    )
    def add_announcement(data: AnnouncementIn):
        announcement = {"id": next(ids), **data.model_dump()}
        announcements.append(announcement)
        return announcement

    @app.get("/announcements", response_model=list[Announcement])
    def list_announcements(page: Annotated[Page, Depends(pagination)]):
        return announcements[page.offset : page.offset + page.limit]

    @app.get("/announcements/active", response_model=list[Announcement])
    def active_announcements(
        today: Annotated[date, Depends(get_today)],
        page: Annotated[Page, Depends(pagination)],
    ):
        # Najpierw filtr, potem stronicowanie — strona ma zawierać tylko aktywne ogłoszenia.
        active = [item for item in announcements if item["starts"] <= today <= item["ends"]]
        return active[page.offset : page.offset + page.limit]

    return app
