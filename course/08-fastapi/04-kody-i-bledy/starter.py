# Portfel z kontami — uzupełnij miejsca oznaczone TODO.

from itertools import count

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field


# Modele są gotowe — nie musisz ich zmieniać.
class AccountIn(BaseModel):
    """Dane nowego konta."""

    owner: str = Field(min_length=1, max_length=50)


class Amount(BaseModel):
    """Kwota wpłaty albo wypłaty — w groszach (liczba całkowita większa od zera)."""

    amount: int = Field(gt=0)


class Account(BaseModel):
    """Konto w odpowiedziach API."""

    id: int
    owner: str
    balance: int


def get_account_or_404(accounts: dict[int, dict], account_id: int) -> dict:
    """Zwraca konto o podanym id.

    Gdy konta nie ma, zgłasza HTTPException 404 z detail "Konto {account_id} nie istnieje".
    """
    # TODO
    pass


def create_app() -> FastAPI:
    """Tworzy nową aplikację portfela.

    POST   /accounts                         -> 201, nowe konto z saldem 0
    GET    /accounts/{account_id}            -> 200 albo 404
    POST   /accounts/{account_id}/deposit    -> 200 albo 404
    POST   /accounts/{account_id}/withdraw   -> 200, 404 albo 409 (brak środków)
    DELETE /accounts/{account_id}            -> 204, 404 albo 409 (niezerowe saldo)
    """
    app = FastAPI()
    accounts: dict[int, dict] = {}  # id -> {"id": ..., "owner": ..., "balance": ...}
    ids = count(1)  # next(ids) da kolejno 1, 2, 3, …

    # TODO: pięć endpointów

    return app
