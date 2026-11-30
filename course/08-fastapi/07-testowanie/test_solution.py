"""Sprawdzarka testów napisanych przez Ciebie.

Każdy Twój test uruchamia się dwa razy:
1. jako zwykły test pytesta na działającej aplikacji koszyka (fixture `client` poniżej) — musi przejść,
2. w test_catches_bug na działającej aplikacji, a potem na jej wersji z jednym błędem — tam musi oblać.
"""

import pytest
from fastapi import FastAPI, HTTPException, status
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

# Przed importem: asserty z Twojego pliku dostaną czytelne komunikaty („assert 200 == 201”).
pytest.register_assert_rewrite("solution")

# Zaimportowane funkcje test_* pytest uruchomi jak własne testy tego pliku — z fixture `client`.
from solution import (  # noqa: E402
    test_add_item_returns_201,
    test_delete_missing_returns_404,
    test_delete_removes_item,
    test_rejects_zero_quantity,
    test_same_product_adds_up,
    test_total_quantity_sums_items,
)


class CartItemIn(BaseModel):
    product: str = Field(min_length=1, max_length=50)
    quantity: int = Field(ge=1)


class CartItemWithoutMinimum(BaseModel):
    """Model z błędem „no_minimum”: brak dolnej granicy ilości."""

    product: str = Field(min_length=1, max_length=50)
    quantity: int


def create_cart_app(bug: str | None = None) -> FastAPI:
    """Aplikacja koszyka z treści lekcji; z `bug` — jej wersja z dokładnie jednym błędem."""
    app = FastAPI()
    cart: dict[str, int] = {}
    item_model = CartItemWithoutMinimum if bug == "no_minimum" else CartItemIn
    created = status.HTTP_200_OK if bug == "status_200" else status.HTTP_201_CREATED

    @app.post("/cart/items", status_code=created)
    def add_item(item: item_model) -> dict:
        if bug == "overwrite":
            cart[item.product] = item.quantity
        else:
            cart[item.product] = cart.get(item.product, 0) + item.quantity
        return {"product": item.product, "quantity": cart[item.product]}

    @app.get("/cart")
    def get_cart() -> dict:
        items = [{"product": product, "quantity": quantity} for product, quantity in cart.items()]
        total = len(cart) if bug == "count_products" else sum(cart.values())
        return {"items": items, "total_quantity": total}

    @app.delete("/cart/items/{product}", status_code=status.HTTP_204_NO_CONTENT)
    def remove_item(product: str) -> None:
        if product not in cart:
            if bug == "silent_delete":
                return
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Nie ma takiego produktu w koszyku")
        if bug != "no_delete":
            del cart[product]

    return app


@pytest.fixture
def client():
    """Twoje testy dostają tu klienta świeżej, działającej aplikacji koszyka."""
    return TestClient(create_cart_app())


BUGS = [
    (test_add_item_returns_201, "status_200", "POST /cart/items odpowiada 200 zamiast 201"),
    (test_rejects_zero_quantity, "no_minimum", "koszyk przyjmuje quantity 0"),
    (test_same_product_adds_up, "overwrite", "ponowne dodanie produktu nadpisuje ilość zamiast ją zwiększyć"),
    (test_total_quantity_sums_items, "count_products", "total_quantity liczy produkty zamiast sztuk"),
    (test_delete_missing_returns_404, "silent_delete", "DELETE brakującego produktu odpowiada 204 zamiast 404"),
    (test_delete_removes_item, "no_delete", "DELETE odpowiada 204, ale produkt zostaje w koszyku"),
]


@pytest.mark.parametrize(
    ("your_test", "bug", "description"),
    BUGS,
    ids=[f"{your_test.__name__} | {description}" for your_test, _, description in BUGS],
)
def test_catches_bug(your_test, bug, description):
    # Najpierw Twój test musi przejść na działającej aplikacji — inaczej oblewałby wszystko jak leci…
    your_test(TestClient(create_cart_app()))
    # …a potem oblać na wersji z błędem. W pyteście każdy wyjątek oblewa test, nie tylko AssertionError.
    try:
        with pytest.raises(Exception):
            your_test(TestClient(create_cart_app(bug)))
        return  # Twój test wykrył błąd — o to chodziło
    except pytest.fail.Exception:
        pass  # pytest.raises: wyjątku nie było, czyli test przeszedł mimo błędu
    pytest.fail(
        f"{your_test.__name__} przechodzi także na wersji z błędem: {description}. "
        "Dopisz asercję, która go wykryje."
    )

