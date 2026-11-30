import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from solution import ContactUpdate, create_app

ALA = {"name": "Ala Kowalska", "email": "ala@example.com"}
BARTEK = {"name": "Bartek Nowak", "email": "bartek@example.com", "favorite": True}
CELINA = {"name": "Celina Wiśniewska", "email": "celina@example.com"}

# Tak wyglądają te trzy kontakty po zapisaniu (id 1, 2, 3).
SAVED = {
    1: {"id": 1, "name": "Ala Kowalska", "email": "ala@example.com", "favorite": False},
    2: {"id": 2, "name": "Bartek Nowak", "email": "bartek@example.com", "favorite": True},
    3: {"id": 3, "name": "Celina Wiśniewska", "email": "celina@example.com", "favorite": False},
}
TAKEN = {"detail": "Kontakt z tym adresem e-mail już istnieje"}


def address_book():
    """Świeża aplikacja z trzema kontaktami: Ala (1), Bartek (2, ulubiony), Celina (3)."""
    client = TestClient(create_app())
    for contact in (ALA, BARTEK, CELINA):
        client.post("/contacts", json=contact)
    return client


def send(client, method, path, payload=None):
    """Wysyła żądanie i zwraca parę (kod statusu, JSON); pusta treść (np. przy 204) to ""."""
    response = client.request(method, path, json=payload)
    body = response.json() if response.content else response.text
    return response.status_code, body


def ids_of(body):
    if isinstance(body, list) and all(isinstance(item, dict) and "id" in item for item in body):
        return [item["id"] for item in body]
    return body


def test_create_contact():
    client = TestClient(create_app())
    result = send(client, "POST", "/contacts", ALA)
    expected = (201, SAVED[1])
    assert result == expected, f"POST /contacts {ALA!r} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_create_favorite_contact():
    client = TestClient(create_app())
    result = send(client, "POST", "/contacts", BARTEK)
    expected = (201, {**SAVED[2], "id": 1})
    assert result == expected, f"POST /contacts {BARTEK!r} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "", "email": "x@example.com"},
        {"name": "x" * 51, "email": "x@example.com"},
        {"name": "Xawery", "email": "xawery.example.com"},
        {"name": "Xawery", "email": "xawery @example.com"},
        {"name": "Xawery"},
        {"email": "x@example.com"},
        {"name": "Xawery", "email": "x@example.com", "favorite": "tak"},
    ],
    ids=["empty-name", "long-name", "email-without-at", "email-with-space", "no-email", "no-name", "favorite-tak"],
)
def test_create_rejects_invalid_data(payload):
    client = TestClient(create_app())
    result = client.post("/contacts", json=payload).status_code
    assert result == 422, f"POST /contacts {payload!r} powinno zwrócić 422, a zwróciło {result!r}"


@pytest.mark.parametrize("email", ["ala@example.com", "ALA@Example.COM"])
def test_create_rejects_taken_email(email):
    client = address_book()
    payload = {"name": "Ala Druga", "email": email}
    result = send(client, "POST", "/contacts", payload)
    expected = (409, TAKEN)
    assert result == expected, f"POST /contacts {payload!r} powinno zwrócić {expected!r}, a zwróciło {result!r}"
    response = client.get("/contacts")
    result = (response.status_code, ids_of(response.json()))
    expected = (200, [1, 2, 3])
    assert result == expected, f"GET /contacts po odrzuconym duplikacie → id powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_list_contacts_empty():
    client = TestClient(create_app())
    result = send(client, "GET", "/contacts")
    expected = (200, [])
    assert result == expected, f"GET /contacts bez kontaktów powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_list_contacts():
    client = address_book()
    result = send(client, "GET", "/contacts")
    expected = (200, [SAVED[1], SAVED[2], SAVED[3]])
    assert result == expected, f"GET /contacts powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(("value", "expected_ids"), [("true", [2]), ("false", [1, 3])])
def test_list_contacts_filtered_by_favorite(value, expected_ids):
    client = address_book()
    response = client.get("/contacts", params={"favorite": value})
    result = (response.status_code, ids_of(response.json()))
    expected = (200, expected_ids)
    assert result == expected, (
        f"GET /contacts?favorite={value} → id powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_list_contacts_rejects_invalid_filter():
    client = address_book()
    result = client.get("/contacts", params={"favorite": "może"}).status_code
    assert result == 422, f"GET /contacts?favorite=może powinno zwrócić 422, a zwróciło {result!r}"


def test_read_contact():
    client = address_book()
    result = send(client, "GET", "/contacts/2")
    expected = (200, SAVED[2])
    assert result == expected, f"GET /contacts/2 powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("method", ["GET", "PATCH", "DELETE"])
@pytest.mark.parametrize("contact_id", [4, 42])
def test_missing_contact_returns_404(method, contact_id):
    client = address_book()
    payload = {"favorite": True} if method == "PATCH" else None
    result = send(client, method, f"/contacts/{contact_id}", payload)
    expected = (404, {"detail": f"Kontakt {contact_id} nie istnieje"})
    call = f"{method} /contacts/{contact_id}" + (f" {payload!r}" if payload else "")
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_contact_id_must_be_a_number():
    client = address_book()
    result = client.get("/contacts/abc").status_code
    assert result == 422, f"GET /contacts/abc powinno zwrócić 422, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("changes", "expected_contact"),
    [
        ({"favorite": True}, {**SAVED[1], "favorite": True}),
        ({"name": "Alicja Kowalska"}, {**SAVED[1], "name": "Alicja Kowalska"}),
        ({"email": "alicja@example.com", "favorite": True}, {**SAVED[1], "email": "alicja@example.com", "favorite": True}),
        ({"email": "ALA@example.com"}, {**SAVED[1], "email": "ALA@example.com"}),  # własny adres wolno zostawić
        ({}, SAVED[1]),  # nic nie przysłano — nic się nie zmienia
    ],
    ids=["favorite", "name", "email-and-favorite", "own-email-other-case", "nothing"],
)
def test_patch_changes_only_sent_fields(changes, expected_contact):
    client = address_book()
    result = send(client, "PATCH", "/contacts/1", changes)
    expected = (200, expected_contact)
    assert result == expected, f"PATCH /contacts/1 {changes!r} powinno zwrócić {expected!r}, a zwróciło {result!r}"
    result = send(client, "GET", "/contacts/1")
    assert result == expected, f"GET /contacts/1 po PATCH {changes!r} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("email", ["bartek@example.com", "Bartek@Example.COM"])
def test_patch_rejects_taken_email(email):
    client = address_book()
    changes = {"email": email, "favorite": True}
    result = send(client, "PATCH", "/contacts/1", changes)
    expected = (409, TAKEN)
    assert result == expected, f"PATCH /contacts/1 {changes!r} powinno zwrócić {expected!r}, a zwróciło {result!r}"
    result = send(client, "GET", "/contacts/1")
    expected = (200, SAVED[1])  # odrzucona zmiana nie zmienia niczego — także favorite
    assert result == expected, f"GET /contacts/1 po odrzuconym PATCH powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    "changes",
    [{"email": "zly-adres"}, {"name": ""}, {"name": "x" * 51}, {"favorite": "może"}],
    ids=["email-without-at", "empty-name", "long-name", "favorite-text"],
)
def test_patch_rejects_invalid_data(changes):
    client = address_book()
    result = client.patch("/contacts/1", json=changes).status_code
    assert result == 422, f"PATCH /contacts/1 {changes!r} powinno zwrócić 422, a zwróciło {result!r}"


def test_delete_contact():
    client = address_book()
    result = send(client, "DELETE", "/contacts/2")
    expected = (204, "")
    assert result == expected, f"DELETE /contacts/2 powinno zwrócić {expected!r}, a zwróciło {result!r}"
    response = client.get("/contacts")
    result = (response.status_code, ids_of(response.json()))
    expected = (200, [1, 3])
    assert result == expected, f"GET /contacts po usunięciu kontaktu 2 → id powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_delete_contact_twice():
    client = address_book()
    client.delete("/contacts/2")
    result = send(client, "DELETE", "/contacts/2")
    expected = (404, {"detail": "Kontakt 2 nie istnieje"})
    assert result == expected, f"drugie DELETE /contacts/2 powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_ids_are_not_reused():
    client = address_book()
    client.delete("/contacts/3")
    payload = {"name": "Dawid", "email": "dawid@example.com"}
    result = send(client, "POST", "/contacts", payload)
    expected = (201, {"id": 4, "name": "Dawid", "email": "dawid@example.com", "favorite": False})
    assert result == expected, (
        f"POST /contacts {payload!r} po usunięciu kontaktu 3 powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_deleted_contact_frees_email():
    client = address_book()
    client.delete("/contacts/1")
    result = send(client, "POST", "/contacts", ALA)
    expected = (201, {**SAVED[1], "id": 4})
    assert result == expected, (
        f"POST /contacts {ALA!r} po usunięciu kontaktu 1 powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("data", "expected"),
    [({}, {}), ({"favorite": True}, {"favorite": True}), ({"name": "Ola", "email": "ola@example.com"}, {"name": "Ola", "email": "ola@example.com"})],
    ids=["nothing", "favorite", "name-and-email"],
)
def test_contact_update_remembers_sent_fields(data, expected):
    result = ContactUpdate(**data).model_dump(exclude_unset=True)
    assert result == expected, (
        f"ContactUpdate(**{data!r}).model_dump(exclude_unset=True) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    "data",
    [{"email": "zly-adres"}, {"name": ""}, {"name": "x" * 51}, {"favorite": "może"}],
    ids=["email-without-at", "empty-name", "long-name", "favorite-text"],
)
def test_contact_update_rejects_invalid_data(data):
    with pytest.raises(ValidationError):
        ContactUpdate(**data)
