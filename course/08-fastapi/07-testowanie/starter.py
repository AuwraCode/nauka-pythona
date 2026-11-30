# Testy API koszyka — uzupełnij testy oznaczone TODO.
# Każdy test dostaje parametr client: TestClient świeżej aplikacji koszyka z treści lekcji.
# Sprawdzarka uruchamia każdy test na działającej aplikacji (ma przejść)
# i na wersji z jednym błędem opisanym w docstringu (ma oblać).


def test_add_item_returns_201(client):
    """POST /cart/items z poprawnymi danymi -> 201 i dodana pozycja.

    Ma wykryć błąd: POST odpowiada 200 zamiast 201.
    """
    # TODO
    pass


def test_rejects_zero_quantity(client):
    """POST /cart/items z quantity 0 -> 422.

    Ma wykryć błąd: koszyk przyjmuje quantity 0.
    """
    # TODO
    pass


def test_same_product_adds_up(client):
    """Ponowne dodanie tego samego produktu zwiększa jego ilość.

    Ma wykryć błąd: drugie dodanie nadpisuje ilość zamiast ją zwiększyć.
    """
    # TODO
    pass


def test_total_quantity_sums_items(client):
    """GET /cart -> total_quantity to suma sztuk wszystkich produktów.

    Ma wykryć błąd: total_quantity liczy produkty zamiast sztuk.
    """
    # TODO
    pass


def test_delete_missing_returns_404(client):
    """DELETE produktu, którego nie ma w koszyku -> 404.

    Ma wykryć błąd: DELETE brakującego produktu odpowiada 204.
    """
    # TODO
    pass


def test_delete_removes_item(client):
    """DELETE produktu z koszyka -> 204, a produkt znika z GET /cart.

    Ma wykryć błąd: DELETE odpowiada 204, ale produkt zostaje w koszyku.
    """
    # TODO
    pass
