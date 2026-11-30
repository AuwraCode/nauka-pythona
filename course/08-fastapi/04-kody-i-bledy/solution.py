# Rozwiązanie wzorcowe — portfel z kontami.

from itertools import count

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field


class AccountIn(BaseModel):
    """Dane nowego konta."""

    owner: str = Field(min_length=1, max_length=50)


class Amount(BaseModel):
    """Kwota wpłaty albo wypłaty — w groszach, żeby uniknąć błędów zaokrągleń floatów."""

    amount: int = Field(gt=0)


class Account(BaseModel):
    """Konto w odpowiedziach API."""

    id: int
    owner: str
    balance: int


def get_account_or_404(accounts: dict[int, dict], account_id: int) -> dict:
    """Zwraca konto o podanym id albo zgłasza HTTPException 404."""
    if account_id not in accounts:
        # raise, a nie return: przerywa endpoint w dowolnym miejscu, nawet z głębi funkcji pomocniczej.
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Konto {account_id} nie istnieje")
    return accounts[account_id]


def create_app() -> FastAPI:
    """Tworzy nową aplikację portfela."""
    app = FastAPI()
    accounts: dict[int, dict] = {}
    ids = count(1)  # 1, 2, 3, … — numery usuniętych kont nigdy nie wracają

    @app.post("/accounts", status_code=status.HTTP_201_CREATED, response_model=Account)
    def open_account(data: AccountIn):
        account = {"id": next(ids), "owner": data.owner, "balance": 0}
        accounts[account["id"]] = account
        return account

    @app.get("/accounts/{account_id}", response_model=Account)
    def get_account(account_id: int):
        return get_account_or_404(accounts, account_id)

    @app.post("/accounts/{account_id}/deposit", response_model=Account)
    def deposit(account_id: int, data: Amount):
        # Kwota jest już sprawdzona (gt=0) — przy amount <= 0 FastAPI odpowiedział 422 bez wywołania funkcji.
        account = get_account_or_404(accounts, account_id)
        account["balance"] += data.amount
        return account

    @app.post("/accounts/{account_id}/withdraw", response_model=Account)
    def withdraw(account_id: int, data: Amount):
        account = get_account_or_404(accounts, account_id)
        if data.amount > account["balance"]:
            # Dane są poprawne, ale kolidują ze stanem konta — to konflikt (409), a nie błąd walidacji (422).
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Brak środków na koncie")
        account["balance"] -= data.amount
        return account

    @app.delete("/accounts/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
    def close_account(account_id: int) -> None:
        account = get_account_or_404(accounts, account_id)
        if account["balance"] != 0:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Nie można usunąć konta z niezerowym saldem"
            )
        del accounts[account_id]  # brak return → 204 z pustą treścią

    return app
