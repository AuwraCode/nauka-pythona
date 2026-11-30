import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from solution import create_app, get_account_or_404


def send(client, method, path, payload=None):
    """Wysyła żądanie i zwraca parę (kod statusu, JSON); pusta treść (np. przy 204) to ""."""
    response = client.request(method, path, json=payload)
    body = response.json() if response.content else response.text
    return response.status_code, body


def describe(method, path, payload=None):
    return f"{method} {path} {payload!r}" if payload is not None else f"{method} {path}"


def client_with_account(owner="Ala", balance=0):
    """Świeża aplikacja z jednym kontem (id 1) i — jeśli trzeba — wpłatą na start."""
    client = TestClient(create_app())
    client.post("/accounts", json={"owner": owner})
    if balance:
        client.post("/accounts/1/deposit", json={"amount": balance})
    return client


def test_open_account():
    client = TestClient(create_app())
    result = send(client, "POST", "/accounts", {"owner": "Ala"})
    expected = (201, {"id": 1, "owner": "Ala", "balance": 0})
    assert result == expected, f"POST /accounts {{'owner': 'Ala'}} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_account_ids_increase():
    client = client_with_account()
    result = send(client, "POST", "/accounts", {"owner": "Bartek"})
    expected = (201, {"id": 2, "owner": "Bartek", "balance": 0})
    assert result == expected, (
        f"drugie POST /accounts {{'owner': 'Bartek'}} powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("payload", [{"owner": ""}, {}, {"owner": "x" * 51}], ids=["empty", "missing", "too-long"])
def test_open_account_rejects_invalid_owner(payload):
    client = TestClient(create_app())
    result = client.post("/accounts", json=payload).status_code
    assert result == 422, f"POST /accounts {payload!r} powinno zwrócić 422, a zwróciło {result!r}"


def test_get_account():
    client = client_with_account(balance=1200)
    result = send(client, "GET", "/accounts/1")
    expected = (200, {"id": 1, "owner": "Ala", "balance": 1200})
    assert result == expected, f"GET /accounts/1 powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("account_id", [2, 99])
def test_get_missing_account(account_id):
    client = client_with_account()
    result = send(client, "GET", f"/accounts/{account_id}")
    expected = (404, {"detail": f"Konto {account_id} nie istnieje"})
    assert result == expected, f"GET /accounts/{account_id} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_account_id_must_be_a_number():
    client = client_with_account()
    result = client.get("/accounts/abc").status_code
    assert result == 422, f"GET /accounts/abc powinno zwrócić 422, a zwróciło {result!r}"


def test_deposit_adds_up():
    client = client_with_account()
    send(client, "POST", "/accounts/1/deposit", {"amount": 5000})
    result = send(client, "POST", "/accounts/1/deposit", {"amount": 2550})
    expected = (200, {"id": 1, "owner": "Ala", "balance": 7550})
    assert result == expected, (
        f"POST /accounts/1/deposit {{'amount': 2550}} po wpłacie 5000 powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("operation", ["deposit", "withdraw"])
def test_operation_on_missing_account(operation):
    client = client_with_account()
    path = f"/accounts/5/{operation}"
    result = send(client, "POST", path, {"amount": 100})
    expected = (404, {"detail": "Konto 5 nie istnieje"})
    assert result == expected, f"POST {path} {{'amount': 100}} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("operation", ["deposit", "withdraw"])
@pytest.mark.parametrize("amount", [0, -100, "sto", 12.5])
def test_amount_must_be_positive_integer(operation, amount):
    client = client_with_account(balance=5000)
    path = f"/accounts/1/{operation}"
    result = client.post(path, json={"amount": amount}).status_code
    assert result == 422, f"POST {path} {{'amount': {amount!r}}} powinno zwrócić 422, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("amount", "balance_after"),
    [(2000, 3000), (5000, 0)],  # wypłata całego salda też jest w porządku
)
def test_withdraw(amount, balance_after):
    client = client_with_account(balance=5000)
    result = send(client, "POST", "/accounts/1/withdraw", {"amount": amount})
    expected = (200, {"id": 1, "owner": "Ala", "balance": balance_after})
    assert result == expected, (
        f"POST /accounts/1/withdraw {{'amount': {amount}}} przy saldzie 5000 powinno zwrócić {expected!r}, "
        f"a zwróciło {result!r}"
    )


def test_withdraw_more_than_balance():
    client = client_with_account(balance=5000)
    result = send(client, "POST", "/accounts/1/withdraw", {"amount": 5001})
    expected = (409, {"detail": "Brak środków na koncie"})
    assert result == expected, (
        f"POST /accounts/1/withdraw {{'amount': 5001}} przy saldzie 5000 powinno zwrócić {expected!r}, "
        f"a zwróciło {result!r}"
    )
    result = send(client, "GET", "/accounts/1")
    expected = (200, {"id": 1, "owner": "Ala", "balance": 5000})
    assert result == expected, f"GET /accounts/1 po odrzuconej wypłacie powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_validation_happens_before_the_handler():
    # Konto 99 nie istnieje, ale kwota jest zła — FastAPI odpowiada 422, zanim wywoła Twoją funkcję.
    client = client_with_account()
    result = client.post("/accounts/99/withdraw", json={"amount": 0}).status_code
    assert result == 422, f"POST /accounts/99/withdraw {{'amount': 0}} powinno zwrócić 422, a zwróciło {result!r}"


def test_close_empty_account():
    client = client_with_account()
    result = send(client, "DELETE", "/accounts/1")
    expected = (204, "")
    assert result == expected, f"DELETE /accounts/1 powinno zwrócić {expected!r}, a zwróciło {result!r}"
    result = send(client, "GET", "/accounts/1")
    expected = (404, {"detail": "Konto 1 nie istnieje"})
    assert result == expected, f"GET /accounts/1 po usunięciu powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_close_account_twice():
    client = client_with_account()
    client.delete("/accounts/1")
    result = send(client, "DELETE", "/accounts/1")
    expected = (404, {"detail": "Konto 1 nie istnieje"})
    assert result == expected, f"drugie DELETE /accounts/1 powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_close_missing_account():
    client = TestClient(create_app())
    result = send(client, "DELETE", "/accounts/3")
    expected = (404, {"detail": "Konto 3 nie istnieje"})
    assert result == expected, f"DELETE /accounts/3 powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_close_account_with_money():
    client = client_with_account(balance=100)
    result = send(client, "DELETE", "/accounts/1")
    expected = (409, {"detail": "Nie można usunąć konta z niezerowym saldem"})
    assert result == expected, f"DELETE /accounts/1 przy saldzie 100 powinno zwrócić {expected!r}, a zwróciło {result!r}"
    result = send(client, "GET", "/accounts/1")
    expected = (200, {"id": 1, "owner": "Ala", "balance": 100})
    assert result == expected, (
        f"GET /accounts/1 po odrzuconym usunięciu powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_ids_are_not_reused():
    client = client_with_account()
    client.post("/accounts", json={"owner": "Bartek"})
    client.delete("/accounts/2")
    result = send(client, "POST", "/accounts", {"owner": "Celina"})
    expected = (201, {"id": 3, "owner": "Celina", "balance": 0})
    assert result == expected, (
        f"POST /accounts {{'owner': 'Celina'}} po usunięciu konta 2 powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_get_account_or_404_returns_account():
    account = {"id": 7, "owner": "Ola", "balance": 0}
    result = get_account_or_404({7: account}, 7)
    assert result == account, f"get_account_or_404({{7: ...}}, 7) powinno zwrócić {account!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(("accounts", "account_id"), [({}, 7), ({1: {"id": 1, "owner": "Ala", "balance": 0}}, 2)])
def test_get_account_or_404_raises(accounts, account_id):
    with pytest.raises(HTTPException) as error:
        get_account_or_404(accounts, account_id)
    result = (error.value.status_code, error.value.detail)
    expected = (404, f"Konto {account_id} nie istnieje")
    assert result == expected, (
        f"get_account_or_404({accounts!r}, {account_id}) → (status_code, detail) powinno zwrócić {expected!r}, "
        f"a zwróciło {result!r}"
    )
