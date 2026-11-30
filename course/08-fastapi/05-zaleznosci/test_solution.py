from datetime import date

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from solution import Page, Settings, create_app, get_settings, get_today, pagination, require_api_key

KEY = {"X-API-Key": "tajny-klucz"}
NOTICE = {"title": "Remont klatki", "starts": "2025-03-01", "ends": "2025-03-31"}

# Cztery ogłoszenia (id 1–4). Daty są w przeszłości celowo: aktywne mogą być tylko wtedy, gdy test
# podmieni get_today — kod, który woła date.today() z pominięciem zależności, nie przejdzie testów.
BOARD = [
    NOTICE,
    {"title": "Zebranie wspólnoty", "starts": "2025-03-15", "ends": "2025-03-15"},
    {"title": "Wymiana wodomierzy", "starts": "2025-04-01", "ends": "2025-04-10"},
    {"title": "Konkurs na balkon", "starts": "2025-02-01", "ends": "2025-03-14"},
]


def ids_of(body):
    if isinstance(body, list) and all(isinstance(item, dict) and "id" in item for item in body):
        return [item["id"] for item in body]
    return body


def board_client(today=None):
    """Świeża aplikacja z ogłoszeniami z BOARD; z today — z podmienioną zależnością get_today."""
    app = create_app()
    client = TestClient(app)
    for item in BOARD:
        client.post("/announcements", json=item, headers=KEY)
    if today is not None:
        app.dependency_overrides[get_today] = lambda: today
    return client


def get_ids(client, path):
    response = client.get(path)
    return response.status_code, ids_of(response.json())


def test_add_announcement():
    client = TestClient(create_app())
    response = client.post("/announcements", json=NOTICE, headers=KEY)
    result = (response.status_code, response.json())
    expected = (201, {"id": 1, **NOTICE})
    assert result == expected, (
        f"POST /announcements {NOTICE!r} z kluczem powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("headers", "expected"),
    [
        ({}, (401, {"detail": "Brak klucza API"})),
        ({"X-API-Key": "zly-klucz"}, (403, {"detail": "Nieprawidłowy klucz API"})),
        ({"X-API-Key": ""}, (403, {"detail": "Nieprawidłowy klucz API"})),
    ],
    ids=["no-key", "wrong-key", "empty-key"],
)
def test_add_requires_valid_key(headers, expected):
    client = TestClient(create_app())
    response = client.post("/announcements", json=NOTICE, headers=headers)
    result = (response.status_code, response.json())
    assert result == expected, (
        f"POST /announcements z nagłówkami {headers!r} powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_key_is_checked_before_body():
    # Zależność z HTTPException przerywa żądanie, zanim FastAPI zgłosi błędy treści (422).
    client = TestClient(create_app())
    response = client.post("/announcements", json={})
    result = (response.status_code, response.json())
    expected = (401, {"detail": "Brak klucza API"})
    assert result == expected, f"POST /announcements {{}} bez klucza powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_rejected_announcement_is_not_saved():
    client = TestClient(create_app())
    client.post("/announcements", json=NOTICE, headers={"X-API-Key": "zly-klucz"})
    result = get_ids(client, "/announcements")
    expected = (200, [])
    assert result == expected, (
        f"GET /announcements po odrzuconym POST powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    "payload",
    [
        {**NOTICE, "title": ""},
        {**NOTICE, "starts": "2025-02-30"},  # nie ma takiego dnia
        {"title": "Bez końca", "starts": "2025-03-01"},
    ],
    ids=["empty-title", "invalid-date", "missing-ends"],
)
def test_add_validates_body(payload):
    client = TestClient(create_app())
    result = client.post("/announcements", json=payload, headers=KEY).status_code
    assert result == 422, f"POST /announcements {payload!r} z kluczem powinno zwrócić 422, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("key", "expected_status"),
    [("tajny-klucz", 403), ("inny-klucz", 201)],
)
def test_key_comes_from_settings_dependency(key, expected_status):
    app = create_app()
    app.dependency_overrides[get_settings] = lambda: Settings(api_key="inny-klucz")
    client = TestClient(app)
    result = client.post("/announcements", json=NOTICE, headers={"X-API-Key": key}).status_code
    assert result == expected_status, (
        f"POST /announcements z kluczem {key!r}, gdy get_settings zwraca api_key='inny-klucz', "
        f"powinno zwrócić {expected_status!r}, a zwróciło {result!r}"
    )


def test_list_announcements_empty():
    client = TestClient(create_app())
    result = get_ids(client, "/announcements")
    expected = (200, [])
    assert result == expected, f"GET /announcements na pustej tablicy powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("query", "expected_ids"),
    [
        ("", [1, 2, 3, 4]),
        ("?limit=2", [1, 2]),
        ("?offset=2", [3, 4]),
        ("?limit=1&offset=1", [2]),
        ("?offset=4", []),  # poza listą
    ],
    ids=["defaults", "limit=2", "offset=2", "limit=1&offset=1", "offset=4"],
)
def test_list_announcements_pagination(query, expected_ids):
    client = board_client()
    result = get_ids(client, f"/announcements{query}")
    expected = (200, expected_ids)
    assert result == expected, (
        f"GET /announcements{query} → id ogłoszeń powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_default_limit_is_ten():
    client = TestClient(create_app())
    for number in range(12):
        client.post("/announcements", json={**NOTICE, "title": f"Ogłoszenie {number + 1}"}, headers=KEY)
    result = get_ids(client, "/announcements")
    expected = (200, list(range(1, 11)))
    assert result == expected, (
        f"GET /announcements przy 12 ogłoszeniach → id powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("path", ["/announcements", "/announcements/active"])
@pytest.mark.parametrize("query", ["?limit=0", "?limit=51", "?offset=-1", "?limit=abc"])
def test_pagination_is_validated(path, query):
    client = board_client(today=date(2025, 3, 15))
    result = client.get(f"{path}{query}").status_code
    assert result == 422, f"GET {path}{query} powinno zwrócić 422, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("today", "expected_ids"),
    [
        (date(2025, 3, 15), [1, 2]),  # pierwszy i ostatni dzień zebrania to ten sam dzień
        (date(2025, 3, 14), [1, 4]),  # ostatni dzień konkursu
        (date(2025, 4, 10), [3]),
        (date(2025, 5, 1), []),
        (date(2025, 1, 1), []),
    ],
    ids=["2025-03-15", "2025-03-14", "2025-04-10", "2025-05-01", "2025-01-01"],
)
def test_active_announcements(today, expected_ids):
    client = board_client(today=today)
    result = get_ids(client, "/announcements/active")
    expected = (200, expected_ids)
    assert result == expected, (
        f"GET /announcements/active, gdy get_today zwraca {today}, → id powinno zwrócić {expected!r}, "
        f"a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("query", "expected_ids"), [("?limit=1", [1]), ("?limit=1&offset=1", [2])], ids=["limit=1", "limit=1&offset=1"]
)
def test_active_announcements_are_paginated(query, expected_ids):
    client = board_client(today=date(2025, 3, 15))
    result = get_ids(client, f"/announcements/active{query}")
    expected = (200, expected_ids)
    assert result == expected, (
        f"GET /announcements/active{query}, gdy get_today zwraca 2025-03-15, → id powinno zwrócić {expected!r}, "
        f"a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("key", "expected"),
    [(None, (401, "Brak klucza API")), ("zly-klucz", (403, "Nieprawidłowy klucz API"))],
    ids=["no-key", "wrong-key"],
)
def test_require_api_key_raises(key, expected):
    with pytest.raises(HTTPException) as error:
        require_api_key(settings=Settings(), x_api_key=key)
    result = (error.value.status_code, error.value.detail)
    assert result == expected, (
        f"require_api_key(settings=Settings(), x_api_key={key!r}) → (status_code, detail) "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_require_api_key_accepts_matching_key():
    result = require_api_key(settings=Settings(api_key="abc"), x_api_key="abc")
    assert result is None, (
        f"require_api_key(settings=Settings(api_key='abc'), x_api_key='abc') powinno zwrócić None, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("kwargs", "expected"),
    [({}, Page(limit=10, offset=0)), ({"limit": 5, "offset": 10}, Page(limit=5, offset=10))],
    ids=["defaults", "custom"],
)
def test_pagination_dependency(kwargs, expected):
    result = pagination(**kwargs)
    call = f"pagination({', '.join(f'{key}={value}' for key, value in kwargs.items())})"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_default_dependencies():
    result = (get_settings(), get_today())
    expected = (Settings(), date.today())
    assert result == expected, f"(get_settings(), get_today()) powinno zwrócić {expected!r}, a zwróciło {result!r}"
