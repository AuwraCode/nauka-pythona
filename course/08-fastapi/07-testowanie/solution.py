# Rozwiązanie wzorcowe — testy API koszyka.
# Każdy test dostaje parametr client: TestClient świeżej aplikacji koszyka (podaje go sprawdzarka,
# tak jak w prawdziwym projekcie zrobiłby to fixture z conftest.py).


def test_add_item_returns_201(client):
    response = client.post("/cart/items", json={"product": "jabłko", "quantity": 2})
    assert response.status_code == 201  # najpierw kod — przy błędzie treść ma inny kształt
    assert response.json() == {"product": "jabłko", "quantity": 2}


def test_rejects_zero_quantity(client):
    response = client.post("/cart/items", json={"product": "jabłko", "quantity": 0})
    assert response.status_code == 422


def test_same_product_adds_up(client):
    client.post("/cart/items", json={"product": "jabłko", "quantity": 2})
    response = client.post("/cart/items", json={"product": "jabłko", "quantity": 3})
    assert response.status_code == 201
    assert response.json() == {"product": "jabłko", "quantity": 5}  # 2 + 3, a nie nadpisane 3


def test_total_quantity_sums_items(client):
    # Dwa produkty po kilka sztuk: suma (5) różni się od liczby produktów (2).
    client.post("/cart/items", json={"product": "jabłko", "quantity": 2})
    client.post("/cart/items", json={"product": "gruszka", "quantity": 3})
    response = client.get("/cart")
    assert response.status_code == 200
    assert response.json()["total_quantity"] == 5


def test_delete_missing_returns_404(client):
    response = client.delete("/cart/items/gruszka")
    assert response.status_code == 404


def test_delete_removes_item(client):
    client.post("/cart/items", json={"product": "jabłko", "quantity": 2})
    response = client.delete("/cart/items/jabłko")
    assert response.status_code == 204
    # Sam kod 204 to za mało — sprawdź skutek: produktu nie ma już w koszyku.
    assert client.get("/cart").json()["items"] == []
