import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from solution import UserIn, UserOut, create_app

VALID = {"username": "jan_kowalski", "email": "jan@example.com", "password": "bardzotajne"}


def post_user(client, payload):
    """POST /users; zwraca parę (kod statusu, JSON)."""
    response = client.post("/users", json=payload)
    return response.status_code, response.json()


def test_register_returns_user_without_password():
    client = TestClient(create_app())
    payload = {"username": "ala_kot", "email": "ala@example.com", "password": "tajne123"}
    result = post_user(client, payload)
    expected = (200, {"id": 1, "username": "ala_kot", "email": "ala@example.com", "age": None})
    assert result == expected, f"POST /users {payload!r} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_register_with_age_and_messy_email():
    client = TestClient(create_app())
    payload = {"username": "ola", "email": " Ola.Nowak@Example.COM ", "password": "12345678", "age": 30}
    result = post_user(client, payload)
    expected = (200, {"id": 1, "username": "ola", "email": "ola.nowak@example.com", "age": 30})
    assert result == expected, f"POST /users {payload!r} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_ids_increase():
    client = TestClient(create_app())
    post_user(client, VALID)
    second = {**VALID, "username": "anna"}
    status, body = post_user(client, second)
    result = (status, body.get("id") if isinstance(body, dict) else body)
    expected = (200, 2)
    assert result == expected, (
        f"drugie POST /users → (status, id) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_list_users_empty():
    client = TestClient(create_app())
    response = client.get("/users")
    result = (response.status_code, response.json())
    expected = (200, [])
    assert result == expected, f"GET /users bez rejestracji powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_list_users_hides_passwords():
    client = TestClient(create_app())
    post_user(client, VALID)
    post_user(client, {"username": "ewa_99", "email": "EWA@example.com", "password": "haslo-ewy", "age": 41})
    response = client.get("/users")
    result = (response.status_code, response.json())
    expected = (
        200,
        [
            {"id": 1, "username": "jan_kowalski", "email": "jan@example.com", "age": None},
            {"id": 2, "username": "ewa_99", "email": "ewa@example.com", "age": 41},
        ],
    )
    assert result == expected, f"GET /users po dwóch rejestracjach powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    "change",
    [
        {"username": "al"},  # za krótka
        {"username": "a" * 21},  # za długa
        {"username": "Jan"},  # wielka litera
        {"username": "jan kowalski"},  # spacja
        {"username": "jan-kowalski"},  # myślnik
        {"email": "jan.example.com"},  # brak @
        {"password": "1234567"},  # 7 znaków
        {"age": 12},
        {"age": 121},
        {"age": "dużo"},
        {"age": 15.5},
    ],
    ids=[
        "username-too-short", "username-too-long", "username-uppercase", "username-space", "username-dash",
        "email-without-at", "password-too-short", "age-12", "age-121", "age-not-a-number", "age-fraction",
    ],
)
def test_register_rejects_invalid_data(change):
    client = TestClient(create_app())
    payload = {**VALID, **change}
    result = client.post("/users", json=payload).status_code
    assert result == 422, f"POST /users {payload!r} powinno zwrócić 422, a zwróciło {result!r}"


@pytest.mark.parametrize("missing", ["username", "email", "password"])
def test_register_requires_fields(missing):
    client = TestClient(create_app())
    payload = {key: value for key, value in VALID.items() if key != missing}
    result = client.post("/users", json=payload).status_code
    assert result == 422, f"POST /users {payload!r} (bez {missing}) powinno zwrócić 422, a zwróciło {result!r}"


@pytest.mark.parametrize(
    "change",
    [
        {"username": "abc"},  # dokładnie 3 znaki
        {"username": "a" * 20},  # dokładnie 20 znaków
        {"username": "user_007"},
        {"age": 13},
        {"age": 120},
        {"age": None},
    ],
    ids=["username-3-chars", "username-20-chars", "username-digits", "age-13", "age-120", "age-null"],
)
def test_register_accepts_boundary_values(change):
    client = TestClient(create_app())
    payload = {**VALID, **change}
    result = client.post("/users", json=payload).status_code
    assert result == 200, f"POST /users {payload!r} powinno zwrócić 200, a zwróciło {result!r}"


def test_rejected_user_is_not_saved():
    client = TestClient(create_app())
    client.post("/users", json={**VALID, "password": "krotkie"})
    response = client.get("/users")
    result = (response.status_code, response.json())
    expected = (200, [])
    assert result == expected, (
        f"GET /users po odrzuconej rejestracji powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_user_in_normalizes_email():
    user = UserIn(username="abc", email="  Kot@Domena.PL ", password="12345678")
    result = (user.email, user.age)
    expected = ("kot@domena.pl", None)
    assert result == expected, (
        f"UserIn(..., email='  Kot@Domena.PL ') → (email, age) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    "data",
    [
        {"username": "ab", "email": "a@b.pl", "password": "12345678"},
        {"username": "abc", "email": "brak-malpy", "password": "12345678"},
        {"username": "abc", "email": "a@b.pl", "password": "123"},
        {"username": "abc", "email": "a@b.pl", "password": "12345678", "age": 200},
        {"username": "abc", "password": "12345678"},
    ],
    ids=["username-too-short", "email-without-at", "password-too-short", "age-200", "missing-email"],
)
def test_user_in_rejects_invalid_data(data):
    with pytest.raises(ValidationError):
        UserIn(**data)


def test_user_out_has_no_password_field():
    result = sorted(UserOut.model_fields)
    expected = ["age", "email", "id", "username"]
    assert result == expected, f"sorted(UserOut.model_fields) powinno zwrócić {expected!r}, a zwróciło {result!r}"
