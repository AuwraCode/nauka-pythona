# Modele Pydantic

Parametry w adresie wystarczają do wyszukiwania. Gdy klient coś **tworzy**, wysyła dane w **treści żądania**
(body) — zwykle jako JSON, np. `POST /reviews` z `{"author": "Ola", "stars": 5}`. Sprawdzanie każdego pola
ręcznie byłoby żmudne, więc FastAPI używa biblioteki **Pydantic**: kształt danych opisujesz klasą, a ona
sprawdza typy, zamienia je i zgłasza czytelne błędy.

## Model to klasa z polami

```python
from pydantic import BaseModel


class Product(BaseModel):
    name: str
    price: float
    tags: list[str] = []


product = Product(name="Kawa", price="12.5")
product.price          # 12.5 — napis "12.5" zamieniony na float
product.model_dump()   # {'name': 'Kawa', 'price': 12.5, 'tags': []}
Product.model_validate({"name": "Herbata", "price": 9})
# Product(name='Herbata', price=9.0, tags=[])
```

Pole bez wartości domyślnej jest wymagane, a z wartością domyślną — opcjonalne. Pułapka mutowalnej wartości
domyślnej z modułu 03 tu nie występuje: Pydantic daje każdemu obiektowi własną kopię listy `[]`.
`model_dump()` zamienia model z powrotem na słownik, a `model_validate()` buduje model ze słownika.

Gdy dane nie pasują do modelu, Pydantic zgłasza `ValidationError`:

```python
from pydantic import ValidationError

try:
    Product(name="Kawa", price="dużo")
except ValidationError as error:
    error.errors()[0]["loc"]    # ('price',) — które pole
    error.errors()[0]["type"]   # 'float_parsing' — co jest nie tak
```

## Ograniczenia pól: `Field`

Te same reguły, które znasz z `Query` i `Path` (`ge`, `le`, `min_length`, `pattern`…), w modelu zapisujesz
przez `Field`:

```python
from pydantic import BaseModel, Field


class Review(BaseModel):
    author: str = Field(min_length=2, max_length=30)
    stars: int = Field(ge=1, le=5)
    comment: str | None = Field(default=None, max_length=200)


Review(author="Ola", stars=5)
# Review(author='Ola', stars=5, comment=None)
Review(author="O", stars=6)
# ValidationError: 2 validation errors — author i stars
```

Pole opcjonalne potrzebuje wartości domyślnej: `comment: str | None = None` albo, gdy są też reguły,
`Field(default=None, ...)`. Sama adnotacja `str | None` **bez** `= ...` znaczy „pole wymagane, choć może
mieć wartość `None`” — brak go w danych to błąd `Field required`.

## Modele zagnieżdżone

Pole może być innym modelem — wtedy zagnieżdżony słownik też przechodzi walidację:

```python
class Address(BaseModel):
    city: str = Field(min_length=2)
    zip_code: str = Field(pattern=r"^\d{2}-\d{3}$")


class Customer(BaseModel):
    name: str
    address: Address


customer = Customer(
    name="Ola", address={"city": "Kraków", "zip_code": "30-001"}
)
customer.address.city
# 'Kraków' — słownik zamienił się w obiekt Address
Customer(name="Ola", address={"city": "Kraków", "zip_code": "30001"})
# ValidationError: loc ('address', 'zip_code'),
# type 'string_pattern_mismatch'
```

## Własna reguła: `@field_validator`

Gdy gotowe reguły nie wystarczą, dopisz metodę-walidator. Dostaje wartość pola (już po sprawdzeniu typu),
a to, co **zwróci**, trafi do modelu. `ValueError` zgłoszony w środku zamienia się w zwykły błąd walidacji:

```python
from pydantic import BaseModel, field_validator


class Tag(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        value = value.strip().lower()
        if " " in value:
            raise ValueError("tag nie może zawierać spacji")
        return value


Tag(name="  Python ")
# Tag(name='python')
Tag(name="dwa słowa")
# ValidationError: Value error, tag nie może zawierać spacji
```

## Model jako treść żądania

Parametr endpointu z typem modelu FastAPI czyta z treści żądania:

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()


@app.post("/reviews")
def add_review(review: Review):
    return {"received": review.model_dump()}


client = TestClient(app)
client.post("/reviews", json={"author": "Ola", "stars": 5}).json()
# {'received': {'author': 'Ola', 'stars': 5, 'comment': None}}
```

Co się dzieje przy `client.post("/reviews", json={...})` — krok po kroku:

1. `TestClient` zamienia słownik z `json=` na tekst JSON i dodaje nagłówek `content-type: application/json`.
2. FastAPI widzi, że parametr `review` ma typ modelu, więc szuka danych w treści żądania, a nie w adresie.
3. Zamienia tekst JSON na słownik i waliduje go modelem `Review`.
4. Jeśli coś się nie zgadza, odpowiada **422**, a `add_review` się nie wykonuje:

   ```python
   response = client.post("/reviews", json={"author": "Ola", "stars": 6})
   response.status_code   # 422
   response.json()["detail"][0]["loc"]
   # ['body', 'stars'] — pole stars w treści żądania
   response.json()["detail"][0]["msg"]
   # 'Input should be less than or equal to 5'
   ```

5. Jeśli wszystko gra, wywołuje `add_review(review=Review(...))` — w środku masz gotowy obiekt
   z atrybutami (`review.stars`), a nie surowy słownik.
6. Wynik funkcji zamienia na JSON, jak w poprzednich lekcjach.

Pydantic jest przy tym wyrozumiały wobec typów: `"stars": "5"` przejdzie jako liczba `5`, ale `"stars": 4.5`
już nie (błąd `int_from_float` — nie da się tego zamienić bez utraty części ułamkowej).

## Model odpowiedzi: `response_model`

Dane, które przychodzą, i dane, które wychodzą, to często co innego. Pracownik ma pensję, ale lista
pracowników w API nie powinna jej pokazywać. `response_model` w dekoratorze mówi FastAPI, jak ma wyglądać
**odpowiedź** — pola spoza modelu zostają wycięte:

```python
class EmployeeIn(BaseModel):
    name: str
    salary: int


class EmployeeOut(BaseModel):
    id: int
    name: str


def create_app() -> FastAPI:
    app = FastAPI()
    employees: list[dict] = []

    @app.post("/employees", response_model=EmployeeOut)
    def hire(employee: EmployeeIn):
        record = {"id": len(employees) + 1, **employee.model_dump()}
        employees.append(record)
        return record           # zawiera salary…

    return app


client = TestClient(create_app())
client.post("/employees", json={"name": "Ola", "salary": 9000}).json()
# {'id': 1, 'name': 'Ola'} — …ale odpowiedź ma tylko pola EmployeeOut
```

Endpoint zwracający listę dostaje `response_model=list[EmployeeOut]` — wtedy filtr działa na każdym
elemencie. `response_model` też waliduje: gdy funkcja zwróci za mało danych (np. słownik bez `id`), to błąd
po stronie serwera, a nie klienta — `TestClient` pokaże wtedy wyjątek `ResponseValidationError`.

## Typowe błędy

**Zwracanie modelu wejściowego bez `response_model`** — klient dostaje wszystko, co przyszło, łącznie
z polami, które miały zostać na serwerze:

```python
@app.post("/employees")
def hire(employee: EmployeeIn):
    # ❌ odpowiedź: {'name': 'Ola', 'salary': 9000}
    return employee
```

```python
@app.post("/employees", response_model=EmployeeOut)
def hire(employee: EmployeeIn):
    # ✅ odpowiedź: {'id': 1, 'name': 'Ola'}
    return {"id": 1, **employee.model_dump()}
```

**Walidator bez `return`** — wynik metody trafia do modelu, a funkcja bez `return` zwraca `None`:

```python
@field_validator("name")
@classmethod
def clean_name(cls, value):
    value.strip().lower()         # ❌ Tag(name=" Py ") → Tag(name=None)
    return value.strip().lower()  # ✅ Tag(name=" Py ") → Tag(name='py')
```

**`dict` zamiast modelu** — FastAPI nie ma czego sprawdzać, więc przepuści byle co:

```python
# ❌ przyjmie np. {"stars": "bardzo dużo"}
def add_review(review: dict):
# ✅ złe dane → 422, zanim funkcja się wykona
def add_review(review: Review):
```

**Pole „opcjonalne” bez wartości domyślnej:**

```python
# ❌ wymagane — {"author": "Ola", "stars": 5} → 422 „Field required”
comment: str | None
# ✅ można je pominąć
comment: str | None = None
```

## Zadanie

Napisz rejestrację użytkowników z dwoma modelami i dwoma endpointami.

1. **`UserIn`** — model treści żądania:
   - `username` — napis, 3–20 znaków, tylko małe litery `a–z`, cyfry i `_` (użyj `pattern=r"^[a-z0-9_]+$"`),
   - `email` — napis; walidator `@field_validator("email")` usuwa spacje z brzegów (`strip()`)
     i zamienia adres na małe litery (`lower()`); jeśli w adresie nie ma `@`, zgłasza `ValueError`,
   - `password` — napis, co najmniej 8 znaków,
   - `age` — liczba całkowita od 13 do 120 albo `None`; pole opcjonalne, domyślnie `None`.

   Złe dane w `UserIn(...)` mają zgłaszać `ValidationError`. Przykład:
   `UserIn(username="abc", email="  Kot@Domena.PL ", password="12345678")` daje `email == "kot@domena.pl"`
   i `age is None`.
2. **`UserOut`** — model odpowiedzi z polami `id` (int), `username`, `email` i `age` (int albo `None`) —
   **bez** `password`.
3. **`POST /users`** — przyjmuje `UserIn`, zapisuje użytkownika w liście `users` (razem z hasłem) i zwraca
   go jako `UserOut` (`response_model=UserOut`) z kodem `200`. Id nadawaj kolejno od 1. Przykład:
   `{"username": "ala_kot", "email": "ala@example.com", "password": "tajne123"}` →
   `{"id": 1, "username": "ala_kot", "email": "ala@example.com", "age": None}`.
   Złe albo brakujące dane → 422 (FastAPI zrobi to sam na podstawie modelu), a odrzucony użytkownik
   nie trafia do listy.
4. **`GET /users`** — wszyscy zarejestrowani jako lista `UserOut` (`response_model=list[UserOut]`),
   w kolejności rejestracji, bez haseł. Bez rejestracji → `[]`.

Kody 201 i obsługę powtórzonych nazw poznasz w kolejnych lekcjach — tutaj `POST` odpowiada domyślnym `200`,
a dwa konta o tej samej nazwie są dozwolone.
