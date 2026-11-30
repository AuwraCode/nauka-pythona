# Rozwiązanie wzorcowe — rejestracja użytkowników.

from fastapi import FastAPI
from pydantic import BaseModel, Field, field_validator


class UserIn(BaseModel):
    """Dane z formularza rejestracji — to, co przysyła klient."""

    username: str = Field(min_length=3, max_length=20, pattern=r"^[a-z0-9_]+$")
    email: str
    password: str = Field(min_length=8)
    age: int | None = Field(default=None, ge=13, le=120)  # opcjonalne: brak w JSON → None

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        """Usuwa spacje z brzegów i zamienia adres na małe litery."""
        value = value.strip().lower()
        if "@" not in value:
            raise ValueError("adres e-mail musi zawierać @")  # Pydantic zamieni to na błąd walidacji
        return value  # bez return pole dostałoby wartość None


class UserOut(BaseModel):
    """Dane użytkownika w odpowiedzi — bez hasła."""

    id: int
    username: str
    email: str
    age: int | None


def create_app() -> FastAPI:
    """Tworzy nową aplikację z rejestracją użytkowników."""
    app = FastAPI()
    users: list[dict] = []  # zapisani użytkownicy — razem z hasłem

    @app.post("/users", response_model=UserOut)
    def register(user: UserIn):
        # Tu dane są już sprawdzone: przy złym JSON FastAPI odpowiedziałby 422 bez wywołania funkcji.
        record = {"id": len(users) + 1, **user.model_dump()}
        users.append(record)
        return record  # response_model=UserOut wytnie z odpowiedzi pole password

    @app.get("/users", response_model=list[UserOut])
    def list_users():
        return users

    return app
