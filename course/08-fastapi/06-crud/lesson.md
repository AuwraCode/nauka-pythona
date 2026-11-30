# CRUD w pamięci

**CRUD** to cztery operacje, z których składa się większość API: **C**reate (utwórz), **R**ead (odczytaj),
**U**pdate (zmień) i **D**elete (usuń). W tej lekcji łączysz wszystko, co już znasz — modele, parametry,
kody statusu i `HTTPException` — w komplet endpointów dla jednego rodzaju danych.

## CRUD a metody HTTP

Zasób ma ścieżkę w liczbie mnogiej (`/products`), a konkretny element — id w ścieżce (`/products/7`):

| operacja | żądanie | sukces | typowe błędy |
|---|---|---|---|
| utwórz | `POST /products` | 201 + nowy element | 422, 409 |
| lista | `GET /products` | 200 + lista (może być pusta) | 422 (złe filtry) |
| odczyt | `GET /products/{id}` | 200 + element | 404 |
| zmiana części pól | `PATCH /products/{id}` | 200 + element po zmianie | 404, 409, 422 |
| usunięcie | `DELETE /products/{id}` | 204 bez treści | 404 |

Jest jeszcze `PUT /products/{id}`, który podmienia **cały** element — klient przysyła wtedy komplet pól,
jak przy tworzeniu. `PATCH` zmienia tylko te pola, które klient przysłał, i tym zajmiesz się w zadaniu.

## Magazyn w pamięci

Prawdziwe API trzyma dane w bazie (moduł 09). Do nauki wystarczy słownik w fabryce — każdy test dostaje
nowy, pusty magazyn:

```python
from itertools import count

from fastapi import FastAPI


def create_app() -> FastAPI:
    app = FastAPI()
    products: dict[int, dict] = {}  # id -> produkt
    ids = count(1)                  # next(ids) → 1, 2, 3, …
    ...
    return app
```

Słownik po id daje szybkie `products[product_id]`, `product_id in products` i `del products[product_id]`,
a przy tym pamięta kolejność dodawania — `list(products.values())` to lista w kolejności rosnących id.

Dlaczego `count(1)`, a nie `len(products) + 1`? Bo po usunięciu elementu długość maleje i numer się powtarza:

| krok | `len(tasks) + 1` | magazyn po kroku |
|---|---|---|
| dodaj „a” | 1 | `{1: 'a'}` |
| dodaj „b” | 2 | `{1: 'a', 2: 'b'}` |
| usuń 1 | — | `{2: 'b'}` |
| dodaj „c” | **2** — już zajęte! | `{2: 'c'}` — „b” zniknęło bez śladu |

`count(1)` pamięta, ile numerów już wydał, i nigdy się nie cofa: po 1 i 2 zawsze da 3. Zawodzi też
`max(tasks) + 1` — gdy usuniesz element o największym id, jego numer wróci.

## Model zmiany: `exclude_unset`

Model do `PATCH` ma te same pola co model tworzenia, ale wszystkie opcjonalne:

```python
from pydantic import BaseModel, Field

SKU = r"^[A-Z]{3}-\d{3}$"


class ProductUpdate(BaseModel):
    sku: str | None = Field(default=None, pattern=SKU)
    name: str | None = Field(default=None, min_length=1)
    quantity: int | None = Field(default=None, ge=0)


update = ProductUpdate.model_validate({"quantity": 5})
update.model_dump()
# {'sku': None, 'name': None, 'quantity': 5}
update.model_dump(exclude_unset=True)
# {'quantity': 5} — tylko to, co klient przysłał
```

`exclude_unset=True` odróżnia „klient nie przysłał pola” od „pole ma wartość”. Bez tego każda zmiana
nadpisałaby pozostałe pola wartością `None`.

## Przykład: magazyn produktów z unikalnym kodem

Produkt ma kod SKU, który nie może się powtarzać. Próba zajęcia cudzego kodu to konflikt — **409**: dane są
poprawne, ale kolidują z tym, co już jest w magazynie. Oto tworzenie i zmiana (z modelem `ProductUpdate`
z poprzedniego przykładu):

```python
from itertools import count

from fastapi import FastAPI, HTTPException, status
from fastapi.testclient import TestClient


class ProductIn(BaseModel):
    sku: str = Field(pattern=SKU)  # np. KAW-001
    name: str = Field(min_length=1)
    quantity: int = Field(default=0, ge=0)


def create_app() -> FastAPI:
    app = FastAPI()
    products: dict[int, dict] = {}
    ids = count(1)

    def find_product_or_404(product_id: int) -> dict:
        if product_id not in products:
            raise HTTPException(
                status_code=404, detail="Produkt nie istnieje"
            )
        return products[product_id]

    def ensure_sku_free(sku: str, owner_id: int | None = None) -> None:
        for product in products.values():
            if product["sku"] == sku and product["id"] != owner_id:
                raise HTTPException(
                    status_code=409, detail="Kod SKU jest już zajęty"
                )

    @app.post("/products", status_code=status.HTTP_201_CREATED)
    def create_product(data: ProductIn):
        ensure_sku_free(data.sku)           # najpierw sprawdź…
        product = {"id": next(ids), **data.model_dump()}
        products[product["id"]] = product   # …dopiero potem zapisz
        return product

    @app.patch("/products/{product_id}")
    def update_product(product_id: int, data: ProductUpdate):
        product = find_product_or_404(product_id)
        changes = data.model_dump(exclude_unset=True)
        if "sku" in changes:
            ensure_sku_free(changes["sku"], owner_id=product_id)
        product.update(changes)
        return product

    return app


client = TestClient(create_app())
client.post(
    "/products", json={"sku": "KAW-001", "name": "Kawa ziarnista"}
).json()
# {'id': 1, 'sku': 'KAW-001', 'name': 'Kawa ziarnista', 'quantity': 0}
client.post(
    "/products",
    json={"sku": "HER-001", "name": "Herbata", "quantity": 12}
).json()
# {'id': 2, 'sku': 'HER-001', 'name': 'Herbata', 'quantity': 12}
client.post(
    "/products", json={"sku": "KAW-001", "name": "Kawa mielona"}
)
# 409 {'detail': 'Kod SKU jest już zajęty'}
client.patch(
    "/products/1",
    json={"sku": "KAW-001", "name": "Kawa ziarnista 1 kg"}
).json()
# {'id': 1, 'sku': 'KAW-001', 'name': 'Kawa ziarnista 1 kg',
#  'quantity': 0} — własny kod nie koliduje
client.patch("/products/1", json={"sku": "HER-001"})
# 409 {'detail': 'Kod SKU jest już zajęty'} — ten kod ma produkt 2
```

Parametr `owner_id` pomija sam zmieniany produkt — produkt, który zostawia **własny** kod, nie koliduje
sam ze sobą.

`PATCH /products/1` z `{"quantity": 30}` — krok po kroku:

| krok | co się dzieje | wynik |
|---|---|---|
| 1 | FastAPI: `product_id = 1`, body → `ProductUpdate(quantity=30)` | przy złych danych od razu 422 |
| 2 | `find_product_or_404(1)` | produkt albo 404 |
| 3 | `changes = data.model_dump(exclude_unset=True)` | `{'quantity': 30}` |
| 4 | `"sku" in changes`? | nie — nie ma czego sprawdzać |
| 5 | `product.update(changes)` | zmienia się tylko `quantity` |
| 6 | `return product` | 200 `{'id': 1, 'sku': 'KAW-001', 'name': 'Kawa ziarnista 1 kg', 'quantity': 30}` |

Wszystkie sprawdzenia (404, 409) stoją **przed** `product.update(...)` — odrzucona zmiana nie może zmienić
niczego, nawet pól, które same w sobie były w porządku.

## Odczyt i usuwanie

Te endpointy znasz z poprzedniej lekcji: `GET /products/{product_id}` zwraca `find_product_or_404(...)`,
a `DELETE` po znalezieniu elementu robi `del products[product_id]` i odpowiada 204 bez treści. Lista to
`list(products.values())`, opcjonalnie przefiltrowana parametrem zapytania — pamiętaj o `is not None`.

## Typowe błędy

**`len(...) + 1` jako nowe id** — po usunięciu elementu numer się powtarza i nadpisuje istniejący:

```python
new_id = len(products) + 1   # ❌ po DELETE może trafić w zajęty numer
new_id = next(ids)           # ✅ ids = count(1) — numery tylko rosną
```

**PATCH bez `exclude_unset`** — pola, których klient nie przysłał, zamieniają się w `None`:

```python
# ❌ {"quantity": 5} kasuje sku i name
product.update(data.model_dump())
# ✅ zmienia tylko quantity
product.update(data.model_dump(exclude_unset=True))
```

**Sprawdzanie unikalności bez pomijania samego siebie** — zmiana, która zostawia własną wartość, dostaje 409:

```python
# ❌ koliduje sam ze sobą
if product["sku"] == sku:
# ✅ konflikt tylko z innym produktem
if product["sku"] == sku and product["id"] != owner_id:
```

**Widok `dict.values()` bez `response_model`** — FastAPI nie umie go zamienić na JSON i kończy żądanie
błędem serwera:

```python
# ❌ ValueError przy tworzeniu odpowiedzi
return products.values()
# ✅ zwykła lista
return list(products.values())
```

## Zadanie

Zbuduj książkę adresową. Modele `ContactIn` i `Contact` są gotowe w starterze; adres e-mail musi pasować do
`EMAIL_PATTERN` (coś@coś, bez spacji). Zawartość `detail` w błędach podaj dokładnie tak jak niżej.

1. **`ContactUpdate`** — model do `PATCH` z polami `name`, `email` i `favorite`, wszystkie opcjonalne
   (domyślnie `None`), z tymi samymi regułami co w `ContactIn`: `name` 1–50 znaków, `email` zgodny
   z `EMAIL_PATTERN`, `favorite` typu `bool`. Złe dane → `ValidationError`, a
   `ContactUpdate(favorite=True).model_dump(exclude_unset=True)` → `{"favorite": True}`.
2. **`POST /contacts`** — body `ContactIn` → **201** i kontakt `{"id": 1, "name": "Ala Kowalska",
   "email": "ala@example.com", "favorite": False}`. Id kolejno od 1; numery usuniętych kontaktów nie wracają.
   Adres e-mail, który ma już inny kontakt — **bez względu na wielkość liter** (`ALA@Example.COM` to ten sam
   adres co `ala@example.com`) — → **409** z `detail` `"Kontakt z tym adresem e-mail już istnieje"`, a nowy
   kontakt nie zostaje zapisany. Adres zapisuj tak, jak przyszedł. Złe dane → 422.
3. **`GET /contacts`** — lista kontaktów w kolejności według id (bez kontaktów → `[]`). Opcjonalny parametr
   zapytania `favorite` (`bool`): `?favorite=true` zostawia tylko ulubione, `?favorite=false` — pozostałe;
   wartość, która nie jest wartością logiczną (np. `może`) → 422.
4. **`GET /contacts/{contact_id}`** → 200 i kontakt. Nieistniejący → **404** z `detail`
   `"Kontakt {contact_id} nie istnieje"`, np. `"Kontakt 4 nie istnieje"`; id, które nie jest liczbą → 422.
5. **`PATCH /contacts/{contact_id}`** — body `ContactUpdate` → 200 i kontakt po zmianie. Zmieniają się
   **tylko** przysłane pola; pusty obiekt `{}` niczego nie zmienia. Nieistniejący kontakt → 404 (jak wyżej).
   Adres e-mail, który ma już **inny** kontakt (bez względu na wielkość liter) → 409 z tym samym `detail` co
   przy tworzeniu — i wtedy nie zmienia się nic, także pozostałe przysłane pola. Własny adres, nawet zapisany
   innymi literami (`ALA@example.com` dla Ali), jest dozwolony. Złe dane → 422.
6. **`DELETE /contacts/{contact_id}`** → **204** bez treści; kontakt znika z listy, a jego adres e-mail
   można potem użyć ponownie. Nieistniejący kontakt (także usunięty wcześniej) → 404.

Odpowiedzi z kontaktami zwracaj przez `response_model=Contact` albo `list[Contact]`.
