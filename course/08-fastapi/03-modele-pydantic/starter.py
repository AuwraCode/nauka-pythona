# Rejestracja użytkowników — uzupełnij miejsca oznaczone TODO.

from fastapi import FastAPI
from pydantic import BaseModel, Field, field_validator


class UserIn(BaseModel):
    """Dane z formularza rejestracji (treść żądania POST /users).

    username — 3–20 znaków, tylko małe litery a–z, cyfry i _
    email    — walidator: strip() i lower(); bez @ → ValueError
    password — co najmniej 8 znaków
    age      — opcjonalne (domyślnie None), od 13 do 120
    """

    # TODO: pola, ograniczenia Field(...) i walidator @field_validator("email")


class UserOut(BaseModel):
    """Dane użytkownika w odpowiedzi: id, username, email, age — bez hasła."""

    # TODO: pola


def create_app() -> FastAPI:
    """Tworzy nową aplikację z rejestracją użytkowników.

    POST /users -> rejestruje użytkownika i zwraca go jako UserOut (id od 1)
    GET  /users -> lista zarejestrowanych użytkowników jako UserOut
    """
    app = FastAPI()
    users: list[dict] = []  # zapisani użytkownicy

    # TODO: dwa endpointy z response_model

    return app
