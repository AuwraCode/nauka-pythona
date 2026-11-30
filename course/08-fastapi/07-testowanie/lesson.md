# Testowanie API

Do tej pory testy przychodziły gotowe, a Twoim zadaniem było napisać kod, który je przejdzie. Tym razem
role się odwracają: aplikacja jest gotowa, a testy piszesz Ty. Dobry test to nie taki, który przechodzi —
przechodzi też test, który niczego nie sprawdza — tylko taki, który **oblewa, gdy kod jest zepsuty**.

## TestClient w pigułce

| żądanie | jak |
|---|---|
| `GET` z parametrami | `client.get("/products", params={"q": "kawa"})` |
| `POST` z JSON | `client.post("/products", json={"name": "Kawa"})` |
| `PATCH` / `PUT` | `client.patch("/products/1", json={"quantity": 3})` |
| `DELETE` | `client.delete("/products/1")` |
| z nagłówkiem | `client.get("/me", headers={"X-Token": "sezam"})` |

| odpowiedź | co zawiera |
|---|---|
| `response.status_code` | kod statusu, np. `201` |
| `response.json()` | treść JSON jako słownik albo lista |
| `response.text` | surowa treść jako napis (`""` przy 204) |
| `response.headers` | nagłówki, np. `response.headers["content-type"]` |

## Anatomia testu: przygotuj, wykonaj, sprawdź

Weź małe API polubień wpisów na blogu:

```python
import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient


def create_app() -> FastAPI:
    app = FastAPI()
    likes: dict[str, int] = {}  # slug wpisu -> liczba polubień

    @app.post("/posts/{slug}/likes", status_code=201)
    def like(slug: str):
        likes[slug] = likes.get(slug, 0) + 1
        return {"slug": slug, "likes": likes[slug]}

    @app.get("/posts/{slug}/likes")
    def count_likes(slug: str):
        if slug not in likes:
            raise HTTPException(
                status_code=404, detail="Ten wpis nie ma polubień"
            )
        return {"slug": slug, "likes": likes[slug]}

    @app.delete("/posts/{slug}/likes", status_code=204)
    def reset_likes(slug: str) -> None:
        likes.pop(slug, None)

    return app


def test_second_like_increases_counter():
    # przygotuj: świeża aplikacja…
    client = TestClient(create_app())
    # …i jedno polubienie na start
    client.post("/posts/hello/likes")

    # wykonaj: dokładnie to, co testujesz
    response = client.post("/posts/hello/likes")

    # sprawdź: najpierw kod…
    assert response.status_code == 201
    # …potem treść
    assert response.json() == {"slug": "hello", "likes": 2}
```

Trzy części testu to **przygotuj** (stan, od którego zaczynasz), **wykonaj** (jedno testowane żądanie)
i **sprawdź** (asercje). Kod statusu sprawdzaj przed treścią: przy błędzie treść ma zupełnie inny kształt
(`{"detail": ...}`), więc `response.json()["likes"]` skończyłoby się mało czytelnym `KeyError`, a
`assert response.status_code == 201` od razu powie „przyszło 404”.

## Fixture `client`

Świeżą aplikację potrzebuje każdy test, więc tworzenie klienta wynieś do **fixture**:

```python
@pytest.fixture
def client():
    return TestClient(create_app())


def test_post_without_likes_returns_404(client):
    response = client.get("/posts/nowy-wpis/likes")
    assert response.status_code == 404
    assert response.json() == {"detail": "Ten wpis nie ma polubień"}
```

pytest widzi parametr o nazwie `client`, wywołuje fixture o tej nazwie i podaje wynik testowi — osobno dla
każdego testu, więc każdy zaczyna od pustej aplikacji. W prawdziwym projekcie fixture'y trzyma się w pliku
`conftest.py`, skąd widzą je wszystkie pliki z testami w folderze. W zadaniu tej lekcji `client` poda Twoim
testom sprawdzarka — dokładnie tak, jak zrobiłby to taki fixture.

## Wiele przypadków: `parametrize`

```python
@pytest.mark.parametrize("slug", ["hello", "witaj-swiecie", "2025"])
def test_first_like_counts_one(client, slug):
    response = client.post(f"/posts/{slug}/likes")
    assert response.status_code == 201
    assert response.json() == {"slug": slug, "likes": 1}
```

Fixture i parametry łączą się bez problemu: pytest uruchomi ten test trzy razy, za każdym razem ze świeżym
`client`.

## Sprawdzaj skutek, nie tylko kod

```python
def test_reset_removes_likes(client):
    client.post("/posts/hello/likes")

    response = client.delete("/posts/hello/likes")

    assert response.status_code == 204
    # skutek: polubień już nie ma
    assert client.get("/posts/hello/likes").status_code == 404
```

Bez ostatniej linijki test przeszedłby także na aplikacji, która odpowiada 204, ale niczego nie usuwa.

## Wyjątki z aplikacji

Gdy endpoint zgłosi nieobsłużony wyjątek, `TestClient` domyślnie przekazuje go prosto do testu — widzisz
pełny traceback zamiast samego „500”:

```python
crashing = FastAPI()


@crashing.get("/boom")
def boom():
    return {"result": 1 / 0}


with pytest.raises(ZeroDivisionError):
    TestClient(crashing).get("/boom")

TestClient(
    crashing, raise_server_exceptions=False
).get("/boom").status_code
# 500 — tak widzi to klient
```

Zależności podmieniasz tak jak w lekcji 05: `app.dependency_overrides[get_today] = lambda: date(2025, 3, 15)`,
a dopiero potem tworzysz `TestClient(app)`.

## Dobry test oblewa zepsuty kod

Jak sprawdzić, czy test coś wnosi? Zepsuj kod i zobacz, czy test to zauważy. Sprawdzarka w tej lekcji robi
to automatycznie: tworzy wersje aplikacji z jednym błędem każda i uruchamia na nich Twoje testy. Test
**wykrywa** błąd, jeśli przechodzi na działającej aplikacji, a na wersji z błędem oblewa. Dla API polubień:

| błąd w aplikacji | test, który go **nie** wykryje | test, który go wykryje |
|---|---|---|
| `POST` odpowiada 200 | sprawdza tylko treść | `assert response.status_code == 201` |
| drugie polubienie nie zwiększa licznika | jedno polubienie i `likes == 1` | dwa polubienia i `likes == 2` |
| `DELETE` niczego nie usuwa | sprawdza tylko kod 204 | po `DELETE` sprawdza, że `GET` daje 404 |

Wniosek: dobieraj dane tak, żeby poprawny i błędny wynik się **różniły**. Jedno polubienie albo jedna sztuka
często daje ten sam wynik w obu wersjach.

## Typowe błędy

**Test bez asercji** — wykonuje żądanie, ale niczego nie sprawdza, więc przechodzi zawsze:

```python
def test_like(client):
    # ❌ przejdzie nawet na zepsutej aplikacji
    client.post("/posts/hello/likes")
```

```python
def test_like(client):
    response = client.post("/posts/hello/likes")
    assert response.status_code == 201   # ✅
```

**`response.json` bez nawiasów** — porównujesz metodę ze słownikiem, a to zawsze `False`:

```python
# ❌ oblewa nawet na działającej aplikacji
assert response.json == {"slug": "hello", "likes": 1}
# ✅
assert response.json() == {"slug": "hello", "likes": 1}
```

**Jeden klient dla wszystkich testów** — stan z jednego testu przechodzi do następnego, a wynik zależy
od kolejności testów:

```python
# ❌ na poziomie modułu, wspólny dla wszystkich testów
client = TestClient(create_app())
```

```python
@pytest.fixture
def client():
    # ✅ nowa aplikacja dla każdego testu
    return TestClient(create_app())
```

**Dane, które nie odróżniają błędu:**

```python
client.post("/posts/hello/likes")
# ❌ 1 wyjdzie też, gdy licznik nie rośnie
assert client.get("/posts/hello/likes").json()["likes"] == 1
```

## Zadanie

Aplikacja koszyka jest gotowa — oto jej kod:

```python
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field


class CartItemIn(BaseModel):
    product: str = Field(min_length=1, max_length=50)
    quantity: int = Field(ge=1)


def create_app() -> FastAPI:
    app = FastAPI()
    cart: dict[str, int] = {}  # produkt -> liczba sztuk

    @app.post("/cart/items", status_code=status.HTTP_201_CREATED)
    def add_item(item: CartItemIn) -> dict:
        cart[item.product] = cart.get(item.product, 0) + item.quantity
        return {"product": item.product, "quantity": cart[item.product]}

    @app.get("/cart")
    def get_cart() -> dict:
        items = [
            {"product": product, "quantity": quantity}
            for product, quantity in cart.items()
        ]
        return {"items": items, "total_quantity": sum(cart.values())}

    @app.delete(
        "/cart/items/{product}", status_code=status.HTTP_204_NO_CONTENT
    )
    def remove_item(product: str) -> None:
        if product not in cart:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Nie ma takiego produktu w koszyku"
            )
        del cart[product]

    return app
```

Czyli:

- `POST /cart/items` z `{"product": "jabłko", "quantity": 2}` → **201** `{"product": "jabłko", "quantity": 2}`.
  Ten sam produkt dodany ponownie **zwiększa** ilość, a odpowiedź podaje łączną liczbę sztuk. `quantity`
  mniejsze niż 1 albo pusty `product` → 422.
- `GET /cart` → 200 `{"items": [{"product": ..., "quantity": ...}, ...], "total_quantity": suma sztuk}`;
  pusty koszyk → `{"items": [], "total_quantity": 0}`.
- `DELETE /cart/items/{product}` → **204** bez treści, a produkt znika z koszyka. Produkt, którego nie ma
  w koszyku → **404** `{"detail": "Nie ma takiego produktu w koszyku"}`.

Napisz sześć testów (nazwy są w starterze). Każdy przyjmuje jeden parametr `client` — `TestClient` świeżej
aplikacji koszyka — i musi **przejść na działającej aplikacji**, a **oblać na wersji z jednym błędem**:

| test | sprawdza | musi wykryć błąd |
|---|---|---|
| `test_add_item_returns_201` | `POST /cart/items` → 201 i dodana pozycja | `POST` odpowiada 200 zamiast 201 |
| `test_rejects_zero_quantity` | `quantity` 0 → 422 | koszyk przyjmuje `quantity` 0 |
| `test_same_product_adds_up` | ponowne dodanie zwiększa ilość | drugie dodanie nadpisuje ilość zamiast ją zwiększyć |
| `test_total_quantity_sums_items` | `total_quantity` to suma sztuk | `total_quantity` liczy produkty zamiast sztuk |
| `test_delete_missing_returns_404` | `DELETE` brakującego produktu → 404 | `DELETE` brakującego produktu odpowiada 204 |
| `test_delete_removes_item` | `DELETE` → 204 i produkt znika | `DELETE` odpowiada 204, ale produkt zostaje |

Zasady sprawdzarki:

- Nie dopisuj do testów innych parametrów ani dekoratorów (`parametrize`, własne fixture'y) — sprawdzarka
  wywołuje każdy test bezpośrednio, podając tylko `client`. Pętle i własne funkcje pomocnicze są w porządku.
- Twoje testy zobaczysz w wynikach pod ich nazwami — to przebieg na działającej aplikacji. Obok są testy
  `test_catches_bug[...]`, po jednym na każdy błąd z tabeli. Komunikat „Oczekiwano zgłoszenia wyjątku
  Exception / Otrzymano brak wyjątku” znaczy, że Twój test **przeszedł** na wersji z błędem, czyli go nie wykrył.
- Test może oblać na dowolnej asercji albo na wyjątku — tak jak w zwykłym pyteście.
