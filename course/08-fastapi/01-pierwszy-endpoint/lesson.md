# Pierwszy endpoint

Do tej pory Twoje funkcje wywoływał test, w tym samym programie. **API** pozwala wywoływać funkcje
przez sieć: klient — przeglądarka, aplikacja mobilna albo inny serwer — wysyła **żądanie HTTP**,
a serwer odsyła **odpowiedź**. FastAPI to biblioteka, która zamienia zwykłe funkcje Pythona
w takie „funkcje dostępne przez HTTP”.

## Żądanie i odpowiedź

Żądanie to przede wszystkim **metoda** i **ścieżka**, np. `GET /menu`. Metoda mówi, co klient chce zrobić:

| metoda | znaczenie | przykład |
|---|---|---|
| `GET` | pobierz dane | `GET /menu` — pokaż menu |
| `POST` | utwórz coś nowego | `POST /orders` — złóż zamówienie |
| `PUT` / `PATCH` | zmień (całość / fragment) | `PATCH /orders/7` — popraw zamówienie nr 7 |
| `DELETE` | usuń | `DELETE /orders/7` — anuluj zamówienie nr 7 |

Odpowiedź to **kod statusu** (liczba mówiąca, jak poszło) i **treść** — w API zwykle w formacie JSON:

| kod | znaczenie |
|---|---|
| `200 OK` | wszystko w porządku |
| `404 Not Found` | pod tą ścieżką nic nie ma |
| `405 Method Not Allowed` | ścieżka istnieje, ale nie dla tej metody |
| `500 Internal Server Error` | błąd w kodzie serwera |

JSON wygląda prawie jak słowniki i listy Pythona. Różnice są drobne: napisy zawsze w cudzysłowie `"`,
`true`/`false` zamiast `True`/`False` i `null` zamiast `None`.

## Pierwsza aplikacja

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def home():
    return {"message": "Cześć!"}
```

`app` to cała aplikacja. Dekorator `@app.get("/")` (dekoratory znasz z modułu 03) rejestruje funkcję
`home` jako obsługę żądań `GET /`. Taką parę „metoda + ścieżka → funkcja” nazywamy **endpointem**.
Nazwa funkcji nie wpływa na adres — liczy się tylko ścieżka w dekoratorze.

## Testowanie bez serwera: `TestClient`

Prawdziwe API działa na serwerze, który czeka na żądania z sieci. Do testów serwer nie jest potrzebny:
`TestClient` wysyła żądania prosto do aplikacji, w tym samym procesie.

```python
from fastapi.testclient import TestClient

client = TestClient(app)
response = client.get("/")
response.status_code   # 200
response.json()        # {'message': 'Cześć!'}
response.text
# '{"message":"Cześć!"}' — surowy JSON, czyli napis
```

Co dzieje się przy `client.get("/")` — krok po kroku:

1. `TestClient` buduje żądanie HTTP: metoda `GET`, ścieżka `/`.
2. FastAPI szuka endpointu pasującego jednocześnie do **metody i ścieżki** — znajduje `home`.
3. Wywołuje `home()` i dostaje słownik `{"message": "Cześć!"}`.
4. Zamienia słownik na tekst JSON i odsyła odpowiedź z kodem `200` i nagłówkiem
   `content-type: application/json`.
5. `response.json()` po stronie testu zamienia JSON z powrotem na słownik Pythona.

## Co może zwrócić endpoint

Wszystko, co da się zapisać jako JSON:

| funkcja zwraca | treść odpowiedzi (`response.text`) | `response.json()` |
|---|---|---|
| `{"a": 1}` | `{"a":1}` | `{'a': 1}` |
| `[1, "a", None, True]` | `[1,"a",null,true]` | `[1, 'a', None, True]` |
| `"tekst"` | `"tekst"` | `'tekst'` |
| `None` (albo brak `return`) | `null` | `None` |

W praktyce endpointy zwracają najczęściej słownik albo listę słowników.

## 404 i 405 — na to FastAPI odpowiada sam

```python
response = client.get("/nie-ma-takiej")
response.status_code   # 404
response.json()        # {'detail': 'Not Found'}

response = client.post("/")
response.status_code   # 405 — „/” istnieje, ale tylko dla GET
response.json()        # {'detail': 'Method Not Allowed'}
```

## Fabryka aplikacji `create_app()`

Gdyby `app` był jedną zmienną globalną, wszystkie testy dzieliłyby jego stan — dane dodane w jednym
teście psułyby wynik następnego. Dlatego w tym module aplikację tworzy funkcja-fabryka. Każde wywołanie
`create_app()` daje nową aplikację z nowym, pustym stanem:

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient


def create_app() -> FastAPI:
    app = FastAPI()
    clicks = []  # stan tej jednej aplikacji

    @app.post("/clicks")
    def click():
        clicks.append(1)
        return {"clicks": len(clicks)}

    @app.get("/clicks")
    def count_clicks():
        return {"clicks": len(clicks)}

    return app


first = TestClient(create_app())
first.post("/clicks")
first.post("/clicks")
first.get("/clicks").json()
# {'clicks': 2}

second = TestClient(create_app())
second.get("/clicks").json()
# {'clicks': 0} — nowa aplikacja, nowy stan
```

Endpointy definiujesz **w środku** `create_app`, na lokalnym `app`, przed `return app`. Dzięki domknięciom
(moduł 03) funkcje `click` i `count_clicks` widzą listę `clicks` z „ich” wywołania fabryki. Stan zmienia
`POST` — `GET` z założenia tylko odczytuje dane.

## Cienki endpoint, logika w zwykłej funkcji

Obliczenia najlepiej trzymać w zwykłej funkcji, a endpoint niech tylko ją woła. Taką funkcję przetestujesz
bez HTTP — także na danych, których endpoint nigdy nie zobaczy:

```python
SCORES = [7, 3, 9]


def summary(numbers):
    if not numbers:
        raise ValueError("lista nie może być pusta")
    return {"best": max(numbers), "total": sum(numbers)}


def create_app() -> FastAPI:
    app = FastAPI()

    @app.get("/scores/summary")
    def scores_summary():
        return summary(SCORES)

    return app


summary([5, 1])
# {'best': 5, 'total': 6}
TestClient(create_app()).get("/scores/summary").json()
# {'best': 9, 'total': 19}
summary([])
# ValueError: lista nie może być pusta
```

## Prawdziwy serwer (dla ciekawych)

W zadaniach serwer nie jest potrzebny. We własnym projekcie (`uv add fastapi uvicorn`) uruchomisz go
tak — tu dla pliku `main.py` z fabryką `create_app`:

```bash
uv run uvicorn main:create_app --factory --reload
```

Pod adresem http://127.0.0.1:8000/docs FastAPI pokazuje wtedy interaktywną dokumentację wszystkich
endpointów — każdy można wywołać prosto z przeglądarki.

## Typowe błędy

**Brak `return`** — funkcja tworzy słownik, ale go nie oddaje, więc klient dostaje `null`:

```python
@app.get("/status")
def status():
    {"status": "ok"}           # ❌ odpowiedź: null
```

```python
@app.get("/status")
def status():
    return {"status": "ok"}    # ✅ odpowiedź: {"status": "ok"}
```

**Endpoint poza fabryką** — dekorator rejestruje go w innej aplikacji niż ta, którą zwraca `create_app`:

```python
app = FastAPI()


# ❌ trafia do globalnego app…
@app.get("/ping")
def ping():
    return {"ping": "pong"}


def create_app() -> FastAPI:
    # …a testy dostają nową, pustą aplikację → 404
    return FastAPI()
```

```python
def create_app() -> FastAPI:
    app = FastAPI()

    @app.get("/ping")          # ✅ w środku fabryki, na lokalnym app
    def ping():
        return {"ping": "pong"}

    return app
```

**Ścieżka bez ukośnika** — FastAPI nie zgłasza błędu, ale taka ścieżka nigdy nie pasuje do żądania:

```python
@app.get("ping")     # ❌ GET /ping → 404
@app.get("/ping")    # ✅
```

**`sort()` zamiast `sorted()`** — `sort()` zmienia listę w miejscu i zwraca `None`:

```python
# ❌ odpowiedź null, a globalna lista zostaje przestawiona
# dla kolejnych żądań
return TOPPINGS.sort()
# ✅ nowa posortowana lista, oryginał bez zmian
return sorted(TOPPINGS)
```

## Zadanie

Zbuduj API menu kawiarni. Dane są już w starterze, w liście `MENU` (pięć pozycji z kluczami `name`,
`price` i `vegan`) — nie zmieniaj ich.

1. **`price_stats(items)`** — zwykła funkcja (nie endpoint). Dostaje listę słowników z kluczem `"price"`
   i zwraca słownik
   `{"count": liczba pozycji, "min_price": najniższa cena, "max_price": najwyższa cena, "average_price": średnia}`.
   Średnią zaokrąglij do 2 miejsc funkcją `round()`. Pozycje mogą mieć też inne klucze — użyj tylko `"price"`.
   Przykład: `price_stats([{"price": 4.0}, {"price": 5.0}, {"price": 7.5}])` →
   `{"count": 3, "min_price": 4.0, "max_price": 7.5, "average_price": 5.5}`.
   Dla pustej listy zgłoś `ValueError`.
2. **`create_app()`** — zwraca nową aplikację `FastAPI` z pięcioma endpointami `GET`, które odpowiadają
   kodem `200`:
   - `GET /` → `{"message": "Witaj w kawiarni!"}`
   - `GET /menu` → całe `MENU`, w oryginalnej kolejności
   - `GET /menu/vegan` → tylko pozycje z `"vegan": True`, w kolejności z `MENU`
   - `GET /menu/names` → same nazwy, posortowane alfabetycznie:
     `["cappuccino", "espresso", "latte owsiane", "sernik", "sorbet malinowy"]`;
     `MENU` ma przy tym zostać w oryginalnej kolejności
   - `GET /menu/stats` → wynik `price_stats(MENU)`, czyli
     `{"count": 5, "min_price": 9.0, "max_price": 16.0, "average_price": 12.9}`

Innych metod nie obsługuj — na `POST /menu` FastAPI sam odpowie `405`, a na nieznaną ścieżkę `404`.

Testy pokazują wynik żądania jako parę `(kod statusu, JSON)`. Na przykład `(404, {'detail': 'Not Found'})`
znaczy, że pod tą ścieżką nie ma jeszcze endpointu.
