# Parametry ścieżki i zapytania

Endpointy z poprzedniej lekcji zawsze zwracały to samo. Prawdziwe API przyjmuje dane od klienta — najprościej
w adresie: w **ścieżce** (`/users/42`) albo w **zapytaniu**, czyli części po znaku `?`
(`/products?category=kawa&limit=3`). FastAPI odczytuje je z sygnatury funkcji, zamienia na właściwe typy
i sprawdza, zanim Twój kod w ogóle się wykona.

## Parametry ścieżki

Fragment ścieżki w klamrach to parametr. Funkcja dostaje go jako argument o tej samej nazwie:

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()


@app.get("/users/{user_id}")
def get_user(user_id: int):
    return {"user_id": user_id, "type": type(user_id).__name__}


client = TestClient(app)
client.get("/users/42").json()   # {'user_id': 42, 'type': 'int'}
```

W adresie wszystko jest tekstem — to adnotacja `int` sprawia, że FastAPI zamienia `"42"` na liczbę `42`.
Gdy się nie da, funkcja nie zostanie wywołana, a klient dostanie **422 Unprocessable Entity**:

```python
response = client.get("/users/abc")
response.status_code   # 422
response.json()
# {'detail': [{'type': 'int_parsing',
#              'loc': ['path', 'user_id'],
#              'msg': 'Input should be a valid integer,
#                      unable to parse string as an integer',
#              'input': 'abc'}]}
```

Każdy błąd na liście `detail` mówi, **co** poszło nie tak (`type`, `msg`), **gdzie** (`loc` — tu parametr
`user_id` w ścieżce) i **co przyszło** (`input`). Ten format zobaczysz przy każdej walidacji w FastAPI.

## Parametry zapytania

Każdy parametr funkcji, którego nie ma w ścieżce, FastAPI czyta z zapytania:

```python
@app.get("/products")
def products(
    category: str, limit: int = 10, in_stock: bool | None = None
):
    return {"category": category, "limit": limit, "in_stock": in_stock}
```

| żądanie | wynik |
|---|---|
| `/products?category=kawa` | `{'category': 'kawa', 'limit': 10, 'in_stock': None}` |
| `/products?category=kawa&limit=3&in_stock=true` | `{'category': 'kawa', 'limit': 3, 'in_stock': True}` |
| `/products?category=kawa&in_stock=no` | `{'category': 'kawa', 'limit': 10, 'in_stock': False}` |
| `/products` | 422 — brak `category` (`'type': 'missing'`) |
| `/products?category=kawa&limit=dużo` | 422 — `'type': 'int_parsing'` |
| `/products?category=kawa&in_stock=tak` | 422 — `'type': 'bool_parsing'` |

Zasady są proste:

- parametr **bez wartości domyślnej** jest wymagany (`category`),
- parametr **z wartością domyślną** jest opcjonalny (`limit` — gdy go brak, wynosi 10),
- `| None = None` znaczy „opcjonalny, a gdy go nie podano — `None`” (`in_stock`).

`bool` rozumie m.in. `true`/`false`, `1`/`0`, `yes`/`no` i `on`/`off`. W testach nie musisz sklejać
adresu ręcznie — `TestClient` zbuduje go ze słownika:

```python
client.get("/products", params={"category": "kawa", "limit": 3}).json()
# {'category': 'kawa', 'limit': 3, 'in_stock': None}
```

## Ograniczenia: `Query`, `Path` i `Annotated`

Sam typ to nie wszystko — często liczba musi mieścić się w zakresie, a napis mieć minimalną długość.
Takie warunki dopisujesz przez `Annotated[typ, ...]`: Python traktuje to jak zwykły typ, a FastAPI odczytuje
z drugiej części dodatkowe reguły — `Path(...)` dla parametru ścieżki, `Query(...)` dla parametru zapytania:

```python
from typing import Annotated

from fastapi import Path, Query


@app.get("/pages/{number}")
def page(
    number: Annotated[int, Path(ge=1)],
    size: Annotated[int, Query(ge=1, le=100)] = 20,
    q: Annotated[str | None, Query(min_length=3)] = None,
):
    return {"number": number, "size": size, "q": q}
```

| reguła | znaczenie | dla |
|---|---|---|
| `ge=1` / `gt=0` | ≥ 1 / > 0 | liczb |
| `le=100` / `lt=100` | ≤ 100 / < 100 | liczb |
| `multiple_of=10` | wielokrotność 10 | liczb |
| `min_length=3` / `max_length=50` | długość napisu | napisów |
| `pattern=r"^[a-z]+$"` | wyrażenie regularne | napisów |

Wartość domyślna stoi po znaku `=`, jak w zwykłej funkcji. W starszych poradnikach zobaczysz też zapis
`size: int = Query(20, ge=1, le=100)` — działa tak samo, ale `Annotated` jest dziś zalecany.

### Krok po kroku: `GET /pages/0?q=ab`

| krok | co robi FastAPI | wynik |
|---|---|---|
| 1 | dopasowuje ścieżkę `/pages/{number}` | `number = "0"` (tekst) |
| 2 | zamienia `number` na `int` i sprawdza `ge=1` | `0` — **błąd**: mniejsze niż 1 |
| 3 | `size` nie podano → wartość domyślna | `20` |
| 4 | sprawdza `q` z regułą `min_length=3` | `"ab"` — **błąd**: za krótkie |
| 5 | są błędy → funkcja `page` **nie jest wywoływana** | 422 z **dwoma** błędami |

FastAPI nie zatrzymuje się na pierwszym błędzie — w `detail` dostajesz wszystkie naraz: jeden z
`'loc': ['path', 'number']`, drugi z `'loc': ['query', 'q']`. Dopiero gdy wszystko się zgadza,
wywołuje funkcję z gotowymi wartościami: `GET /pages/2?size=50&q=kot` → `{'number': 2, 'size': 50, 'q': 'kot'}`.

## Dozwolone wartości: `Literal` i `StrEnum`

Gdy parametr może przyjąć tylko kilka konkretnych napisów, masz dwie możliwości. `Literal` wystarczy
w jednym miejscu, a `StrEnum` przydaje się, gdy tych samych wartości używasz w wielu miejscach kodu:

```python
from enum import StrEnum
from typing import Literal


class Size(StrEnum):
    SMALL = "small"
    LARGE = "large"


Size("small")
# <Size.SMALL: 'small'>
Size("small") == "small"
# True — wartość StrEnum to też zwykły napis
[size.value for size in Size]
# ['small', 'large']
Size("huge")
# ValueError: 'huge' is not a valid Size


@app.get("/coffee/{size}")
def coffee(size: Size, milk: Literal["none", "cow", "oat"] = "none"):
    return {"size": size, "milk": milk}
```

`GET /coffee/large?milk=oat` → `{'size': 'large', 'milk': 'oat'}`, a `GET /coffee/huge` → 422
z komunikatem `"Input should be 'small' or 'large'"`. FastAPI sprawdza enuma dokładnie tak, jak robi to
`Size("huge")` — tylko zamiast `ValueError` odsyła klientowi 422. Wielkość liter ma znaczenie: `"Small"`
też nie przejdzie.

## Typowe błędy

**Stała ścieżka po ścieżce z parametrem** — FastAPI sprawdza endpointy w kolejności definicji, więc
`/users/me` pasuje już do `/users/{user_id}` i kończy się błędem 422 (`"me"` to nie liczba):

```python
# ❌ zdefiniowane pierwsze — przechwytuje też /users/me
@app.get("/users/{user_id}")
def get_user(user_id: int): ...

@app.get("/users/me")
def me(): ...
```

```python
# ✅ stałe ścieżki przed ścieżkami z parametrami
@app.get("/users/me")
def me(): ...

@app.get("/users/{user_id}")
def get_user(user_id: int): ...
```

**Parametr bez typu** — bez adnotacji FastAPI nie wie, na co zamienić tekst z adresu:

```python
# ❌ GET /users/42 → user_id == "42", więc user_id == 42 to False
def get_user(user_id):
# ✅ user_id == 42
def get_user(user_id: int):
```

**`if wartość:` zamiast `if wartość is not None:`** — `0` jest fałszywe, więc filtr z zerem się nie włączy:

```python
# ❌ ?max_price=0 zwraca wszystkie produkty
if max_price:
# ✅ None znaczy „nie podano”, a 0 to zwykła wartość
if max_price is not None:
```

**Ucinanie przed sortowaniem** — wycinek zabiera pierwsze elementy, zanim kolejność się zmieni:

```python
prices = [30, 10, 20, 5]
# ❌ [10, 20, 30] — 5 odpadło, zanim mogło trafić na początek
sorted(prices[:3])
# ✅ [5, 10, 20] — trzy najmniejsze
sorted(prices)[:3]
```

**Zwykły `Enum` zamiast `StrEnum`** — wartość zwykłego `Enum` nie jest napisem, więc porównanie z danymi
po cichu daje `False`:

```python
class Size(Enum): ...       # ❌ Size("small") == "small" → False
class Size(StrEnum): ...    # ✅ Size("small") == "small" → True
```

## Zadanie

Zbuduj wyszukiwarkę katalogu książek. Dane są w starterze, w liście `BOOKS` (siedem książek z kluczami
`id`, `title`, `author`, `year`, `genre`, ułożonych rosnąco po `id`) — nie zmieniaj ich.

1. **`Genre`** — `StrEnum` z pięcioma gatunkami, w tej kolejności: `"fantasy"`, `"sci-fi"`, `"kryminal"`,
   `"klasyka"`, `"romans"` (nazwy w kodzie dowolne, np. `SCI_FI = "sci-fi"`). Inne wartości, np.
   `Genre("horror")` albo `Genre("Fantasy")`, mają zgłaszać `ValueError` — tak działa każdy enum.
2. **`GET /books`** — lista książek (pełne słowniki z `BOOKS`). Parametry zapytania, wszystkie opcjonalne:
   - `genre` — typu `Genre`; jeśli podany, zostają tylko książki z tego gatunku,
   - `year_from` — liczba całkowita; jeśli podana, zostają książki z `year >= year_from`,
   - `sort` — jedno z `"id"`, `"title"`, `"year"`, domyślnie `"id"`; sortuj rosnąco po tym polu,
     a przy remisie zostaw kolejność według `id`,
   - `limit` — liczba całkowita od 1 do 20, domyślnie 5; zwróć najwyżej tyle książek.

   Kolejność: najpierw filtry, potem sortowanie, na końcu limit. Na przykład `GET /books?sort=year`
   zwraca książki o id `[6, 5, 1, 3, 4]`, a `GET /books?genre=romans` → `[]`.
   Zły typ albo wartość spoza zakresu (`limit=0`, `limit=21`, `limit=dużo`, `genre=horror`, `sort=author`,
   `year_from=dawno`) → 422.
3. **`GET /books/decade/{decade}`** — książki wydane w danej dekadzie, w kolejności według `id`:
   dekada `1960` obejmuje lata 1960–1969 (→ id `[3, 4, 7]`), a dekada bez książek zwraca `[]`.
   `decade` musi być liczbą całkowitą podzielną przez 10 — dla `1965` albo `lata60` → 422.
4. **`GET /search?q=...`** — książki, w których `q` występuje w tytule **albo** w autorze, bez względu
   na wielkość liter, w kolejności według `id`: `q=lem` → id `[3, 7]`, `q=xyz` → `[]`.
   `q` jest wymagane i musi mieć co najmniej 2 znaki — bez `q` albo dla `q=a` → 422.

Kody 422 wygeneruje FastAPI, jeśli dobrze opiszesz parametry w sygnaturach — nie sprawdzaj ich ręcznie.
