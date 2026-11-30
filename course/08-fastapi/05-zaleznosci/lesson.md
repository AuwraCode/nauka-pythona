# Zależności (Depends)

Kilka endpointów często potrzebuje tego samego: sprawdzić klucz API, odczytać parametry stronicowania,
sięgnąć po ustawienia albo dzisiejszą datę. Zamiast kopiować ten kod, piszesz **zależność** — zwykłą
funkcję, którą FastAPI wywoła przed endpointem, a jej wynik poda mu jako argument. Zyskujesz coś jeszcze:
w testach każdą zależność można podmienić.

## Pierwsza zależność

```python
from typing import Annotated

from fastapi import Depends, FastAPI, Query
from fastapi.testclient import TestClient

app = FastAPI()


def search_params(
    q: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20
) -> dict:
    return {"q": q, "limit": limit}


@app.get("/products")
def products(params: Annotated[dict, Depends(search_params)]):
    return {"endpoint": "products", **params}


@app.get("/orders")
def orders(params: Annotated[dict, Depends(search_params)]):
    return {"endpoint": "orders", **params}


client = TestClient(app)
client.get("/orders?q=kawa").json()
# {'endpoint': 'orders', 'q': 'kawa', 'limit': 20}
client.get("/products?limit=500")
# 422 — 'loc': ['query', 'limit']
```

`Annotated[dict, Depends(search_params)]` czytaj: „wartość typu `dict`, którą dostarczy `search_params`”.
Oba endpointy mają te same parametry i tę samą walidację, a kod jest w jednym miejscu.

Co się dzieje przy `GET /orders?q=kawa` — krok po kroku:

1. FastAPI widzi parametr `params` z `Depends(search_params)`, więc najpierw zajmuje się zależnością.
2. Odczytuje z żądania parametry **samej zależności** (`q`, `limit`) — dokładnie tak, jak odczytałby
   parametry endpointu — i je waliduje.
3. Wywołuje `search_params(q="kawa", limit=20)` i dostaje `{"q": "kawa", "limit": 20}`.
4. Wywołuje `orders(params={"q": "kawa", "limit": 20})`.

Jeśli w kroku 2 coś się nie zgadza (`limit=500`), odpowiedzią jest 422, a żadna z funkcji się nie wykonuje.

## Zależność, która pilnuje dostępu

Nagłówki żądania odczytasz przez `Header()`. Nazwa parametru zamienia się w nazwę nagłówka: podkreślenia
na myślniki, a wielkość liter nie ma znaczenia — `x_token` czyta nagłówek `X-Token`:

```python
from fastapi import Header, HTTPException


def require_token(
    x_token: Annotated[str | None, Header()] = None
) -> None:
    if x_token != "sezam":
        raise HTTPException(status_code=401, detail="Zły token")


@app.delete(
    "/cache", status_code=204, dependencies=[Depends(require_token)]
)
def clear_cache() -> None: ...


client.delete("/cache").status_code
# 401 — {'detail': 'Zły token'}
client.delete("/cache", headers={"X-Token": "sezam"}).status_code
# 204
```

`dependencies=[Depends(...)]` w dekoratorze uruchamia zależność, gdy jej wynik nie jest potrzebny — liczy
się tylko to, czy zgłosi błąd. Jeśli zgłosi, żądanie kończy się tym błędem, a endpoint się nie wykonuje.
FastAPI rozwiązuje zależności przed sprawdzeniem treści żądania, więc 401 z zależności wygrywa nawet
z błędną treścią (422).

## Zależności zależności

Zależność może mieć własne zależności. FastAPI zbuduje z nich drzewo i wywoła je od dołu:

```python
from pydantic import BaseModel


class Config(BaseModel):
    token: str = "sezam"


def get_config() -> Config:
    return Config()


def require_token(
    config: Annotated[Config, Depends(get_config)],
    x_token: Annotated[str | None, Header()] = None,
) -> None:
    if x_token != config.token:
        raise HTTPException(status_code=401, detail="Zły token")
```

Kolejność: `get_config()` → `require_token(config=..., x_token=...)` → endpoint. Gdy kilka miejsc w jednym
żądaniu potrzebuje tej samej zależności (np. `require_token` i sam endpoint chcą `get_config`), FastAPI
wywołuje ją **raz** i używa wyniku w obu miejscach. Parametr z `Depends` nie ma wartości domyślnej, więc
w sygnaturze stoi przed parametrami, które ją mają — tak wymaga Python.

## Podmiana zależności w testach: `dependency_overrides`

To najważniejsza zaleta zależności. Weź endpoint, którego wynik zależy od daty:

```python
from datetime import date


def get_today() -> date:
    return date.today()


def create_app() -> FastAPI:
    app = FastAPI()

    @app.get("/greeting")
    def greeting(today: Annotated[date, Depends(get_today)]):
        if today.month == 12 and today.day == 24:
            return {"message": "Wesołych Świąt!"}
        return {"message": "Dzień dobry!"}

    return app


app = create_app()
app.dependency_overrides[get_today] = lambda: date(2025, 12, 24)
TestClient(app).get("/greeting").json()
# {'message': 'Wesołych Świąt!'}
TestClient(create_app()).get("/greeting").json()
# {'message': 'Dzień dobry!'} — nowa aplikacja bez podmian
```

Bez podmiany wynik testu zależałby od dnia, w którym go uruchomisz. Zasady:

- kluczem w `dependency_overrides` jest **ta sama funkcja**, która stoi w `Depends(...)` — dlatego zależności
  definiuje się poza `create_app`, żeby test mógł je zaimportować,
- podmiana dotyczy jednego obiektu aplikacji — dzięki `create_app()` każdy test zaczyna bez podmian,
- `app.dependency_overrides.clear()` usuwa wszystkie podmiany.

## Zależność to wciąż zwykła funkcja

Zależność możesz wywołać bez HTTP, podając argumenty ręcznie:

```python
require_token(config=Config(), x_token="sezam")
# None — klucz pasuje
require_token(config=Config(), x_token=None)
# HTTPException: 401 Zły token
search_params()
# {'q': None, 'limit': 20}
```

Ostatnia linijka działa dzięki `Annotated`: wartość domyślna to zwykłe `= 20`. W starym zapisie
`limit: int = Query(20)` wartością domyślną jest obiekt `Query(20)` — wywołanie bez argumentu dałoby
`limit == Query(20)` zamiast liczby 20.

## Typowe błędy

**Wywołanie zależności zamiast przekazania funkcji** — `Depends` potrzebuje samej funkcji; FastAPI wywoła
ją sam przy każdym żądaniu:

```python
# ❌ TypeError: ... is not a callable object
today: Annotated[date, Depends(get_today())]
# ✅
today: Annotated[date, Depends(get_today)]
```

**Gotowa wartość zamiast zależności** — działa, dopóki nie trzeba jej podmienić w teście:

```python
@app.get("/greeting")
def greeting():
    # ❌ test nie ma jak „przestawić kalendarza”
    today = date.today()
```

```python
# ✅ dependency_overrides[get_today]
@app.get("/greeting")
def greeting(today: Annotated[date, Depends(get_today)]):
    ...
```

**Zła nazwa parametru nagłówka** — nagłówek `X-API-Key` czyta tylko parametr `x_api_key`:

```python
# ❌ szuka nagłówka api-key — zawsze None
api_key: Annotated[str | None, Header()] = None
# ✅ X-API-Key
x_api_key: Annotated[str | None, Header()] = None
```

**Funkcja bez `Depends` w `dependencies=`:**

```python
# ❌ AttributeError przy starcie
@app.delete("/cache", dependencies=[require_token])
# ✅
@app.delete("/cache", dependencies=[Depends(require_token)])
```

## Zadanie

Zbuduj tablicę ogłoszeń. Modele `Settings` (z `api_key = "tajny-klucz"`), `Page`, `AnnouncementIn`
i `Announcement` są gotowe w starterze. Zależności zostaw poza `create_app` — testy podmieniają je przez
`app.dependency_overrides`.

1. **`get_settings()`** — zwraca `Settings()`.
2. **`get_today()`** — zwraca `date.today()`.
3. **`require_api_key(settings, x_api_key)`** — sygnatura jest w starterze: `settings` przychodzi
   z zależności `get_settings`, a `x_api_key` z nagłówka `X-API-Key`. Brak nagłówka (`None`) →
   `HTTPException` 401 z `detail` `"Brak klucza API"`. Wartość różna od `settings.api_key` (także pusty
   napis) → 403 z `detail` `"Nieprawidłowy klucz API"`. Poprawny klucz → funkcja po prostu się kończy.
4. **`pagination(limit, offset)`** — parametry zapytania: `limit` od 1 do 50, domyślnie 10; `offset` co
   najmniej 0, domyślnie 0 (zapisz je przez `Annotated` i `Query`). Zwraca `Page(limit=..., offset=...)`;
   `pagination()` → `Page(limit=10, offset=0)`.
5. **`POST /announcements`** — body `AnnouncementIn`, chronione zależnością `require_api_key`. Poprawny
   klucz → **201** i ogłoszenie z id nadawanym kolejno od 1:
   `{"id": 1, "title": "Remont klatki", "starts": "2025-03-01", "ends": "2025-03-31"}`. Bez klucza albo
   ze złym kluczem → 401 / 403 jak w punkcie 3, a ogłoszenie nie trafia na tablicę. Klucz sprawdza
   zależność, więc brak klucza daje 401 także przy błędnej treści. Błędna treść z poprawnym kluczem → 422.
   Klucz ma pochodzić z `get_settings` — gdy test podmieni ustawienia na inny klucz, obowiązuje nowy klucz.
6. **`GET /announcements`** — wszystkie ogłoszenia w kolejności dodania, stronicowane zależnością
   `pagination`: `items[offset : offset + limit]`. Bez ogłoszeń → `[]`. Zły `limit` albo `offset` → 422.
7. **`GET /announcements/active`** — tylko ogłoszenia aktywne dziś, czyli `starts <= dziś <= ends`
   (pierwszy i ostatni dzień się liczą), gdzie „dziś” pochodzi z zależności `get_today`. Najpierw filtr,
   potem stronicowanie przez `pagination`.

Odpowiedzi z ogłoszeniami zwracaj przez `response_model=Announcement` albo `list[Announcement]`.
