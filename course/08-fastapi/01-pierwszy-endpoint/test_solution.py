import pytest
from fastapi.testclient import TestClient

from solution import create_app, price_stats

# Oczekiwana zawartość menu — przepisana, a nie zaimportowana, żeby wyłapać zmiany w danych.
EXPECTED_MENU = [
    {"name": "espresso", "price": 9.0, "vegan": True},
    {"name": "cappuccino", "price": 13.5, "vegan": False},
    {"name": "latte owsiane", "price": 15.0, "vegan": True},
    {"name": "sernik", "price": 16.0, "vegan": False},
    {"name": "sorbet malinowy", "price": 11.0, "vegan": True},
]


def get(path):
    """Wysyła GET do świeżej aplikacji i zwraca parę (kod statusu, JSON)."""
    client = TestClient(create_app())
    response = client.get(path)
    return response.status_code, response.json()


def test_home():
    result = get("/")
    expected = (200, {"message": "Witaj w kawiarni!"})
    assert result == expected, f"GET / powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_menu():
    result = get("/menu")
    expected = (200, EXPECTED_MENU)
    assert result == expected, f"GET /menu powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_vegan_menu():
    result = get("/menu/vegan")
    expected = (200, [item for item in EXPECTED_MENU if item["vegan"]])
    assert result == expected, f"GET /menu/vegan powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_menu_names_sorted():
    result = get("/menu/names")
    expected = (200, ["cappuccino", "espresso", "latte owsiane", "sernik", "sorbet malinowy"])
    assert result == expected, f"GET /menu/names powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_menu_names_keep_menu_order():
    # Sortowanie nazw nie może przestawić samego menu (sort() w miejscu zamiast sorted()).
    client = TestClient(create_app())
    client.get("/menu/names")
    response = client.get("/menu")
    result = (response.status_code, response.json())
    expected = (200, EXPECTED_MENU)
    assert result == expected, (
        f"GET /menu po GET /menu/names powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_menu_stats():
    result = get("/menu/stats")
    expected = (200, {"count": 5, "min_price": 9.0, "max_price": 16.0, "average_price": 12.9})
    assert result == expected, f"GET /menu/stats powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("path", ["/", "/menu", "/menu/vegan", "/menu/names", "/menu/stats"])
def test_endpoints_accept_only_get(path):
    # Ścieżka istnieje, ale tylko dla GET — FastAPI sam odpowiada 405 na inne metody.
    client = TestClient(create_app())
    result = client.post(path).status_code
    assert result == 405, f"POST {path} powinno zwrócić 405, a zwróciło {result!r}"


@pytest.mark.parametrize("path", ["/desserts", "/menu/desserts", "/menu/vegan/cheap"])
def test_unknown_paths_return_404(path):
    client = TestClient(create_app())
    response = client.get(path)
    result = (response.status_code, response.json())
    expected = (404, {"detail": "Not Found"})
    assert result == expected, f"GET {path} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("items", "expected"),
    [
        ([{"price": 10.0}], {"count": 1, "min_price": 10.0, "max_price": 10.0, "average_price": 10.0}),
        (
            [{"price": 4.0}, {"price": 5.0}, {"price": 7.5}],
            {"count": 3, "min_price": 4.0, "max_price": 7.5, "average_price": 5.5},
        ),
        (  # 5 / 3 = 1.666... -> 1.67
            [{"price": 1.0}, {"price": 2.0}, {"price": 2.0}],
            {"count": 3, "min_price": 1.0, "max_price": 2.0, "average_price": 1.67},
        ),
        (  # pozycje mogą mieć też inne klucze, a ceny bywają całkowite
            [{"name": "woda", "price": 3}, {"name": "sok", "price": 8}],
            {"count": 2, "min_price": 3, "max_price": 8, "average_price": 5.5},
        ),
        (  # darmowa pozycja to wciąż pozycja
            [{"price": 2.5}, {"price": 0.0}],
            {"count": 2, "min_price": 0.0, "max_price": 2.5, "average_price": 1.25},
        ),
    ],
    ids=["one-item", "three-items", "rounded-average", "extra-keys-and-ints", "free-item"],
)
def test_price_stats(items, expected):
    result = price_stats(items)
    assert result == pytest.approx(expected), (
        f"price_stats({items!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_price_stats_rejects_empty_list():
    with pytest.raises(ValueError):
        price_stats([])
