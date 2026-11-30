# Kody statusu i błędy

Do tej pory każdy sukces kończył się kodem 200, a błędy (404, 405, 422) generował sam FastAPI. Teraz Twoje
API zacznie samo decydować, jak odpowiedzieć: coś utworzyło (201), nie ma czego zwrócić (204), czegoś nie
znalazło (404) albo dane są poprawne, ale kłócą się z aktualnym stanem (409).

## Kody, które warto znać

| kod | nazwa | kiedy |
|---|---|---|
| `200` | OK | udany odczyt albo zmiana — odpowiedź z treścią |
| `201` | Created | utworzono nowy zasób (zwykle `POST`) |
| `204` | No Content | udało się, ale nie ma czego zwrócić (zwykle `DELETE`) |
| `400` | Bad Request | żądanie bez sensu z powodu, którego nie opisze model |
| `401` | Unauthorized | brak albo zły klucz / login (następna lekcja) |
| `403` | Forbidden | wiadomo, kto pyta, ale nie ma do tego prawa |
| `404` | Not Found | zasób nie istnieje |
| `409` | Conflict | dane poprawne, ale kolidują ze stanem (duplikat, brak miejsc) |
| `422` | Unprocessable Entity | dane nie przeszły walidacji — to robi FastAPI |
| `500` | Internal Server Error | błąd w kodzie serwera |

Pierwsza cyfra mówi najwięcej: **2xx** — sukces, **4xx** — błąd klienta (może poprawić żądanie),
**5xx** — błąd serwera (klient nic nie poradzi).

## Kod sukcesu: `status_code`

Kod, którym endpoint odpowiada, gdy wszystko się uda, podajesz w dekoratorze:

```python
from fastapi import FastAPI, status

app = FastAPI()


@app.post("/notes", status_code=status.HTTP_201_CREATED)
def add_note(): ...


@app.delete("/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(note_id: int) -> None: ...
```

`status.HTTP_201_CREATED` to po prostu liczba `201` — nazwa mówi jednak więcej niż sama liczba. Przy `204`
odpowiedź **nie ma treści**: funkcja nic nie zwraca, a nawet jeśli coś zwróci, FastAPI to pominie.
W testach `response.text` jest wtedy pustym napisem `""`, a `response.json()` kończy się błędem
`JSONDecodeError` — nie ma czego odczytać.

## Błąd na żądanie: `HTTPException`

```python
from fastapi import HTTPException

notes = {1: "Kupić mleko"}


@app.get("/notes/{note_id}")
def get_note(note_id: int):
    if note_id not in notes:
        raise HTTPException(
            status_code=404, detail="Notatka nie istnieje"
        )
    return {"id": note_id, "text": notes[note_id]}
```

`GET /notes/1` → 200 `{'id': 1, 'text': 'Kupić mleko'}`, a `GET /notes/5` → 404
`{'detail': 'Notatka nie istnieje'}` — w tym samym kształcie co błędy, które FastAPI zgłasza sam.

Co się dzieje przy `raise` — krok po kroku:

1. `raise` natychmiast przerywa funkcję: linijka z `return` się nie wykona.
2. Wyjątek „wylatuje” z endpointu do FastAPI.
3. FastAPI rozpoznaje `HTTPException` i zamiast błędu serwera (500) buduje zwykłą odpowiedź: kod ze
   `status_code`, treść `{"detail": ...}`.

`detail` może być dowolną wartością JSON, nie tylko napisem:
`HTTPException(status_code=400, detail={"error": "too_many", "max": 3})` → `{'detail': {'error': 'too_many', 'max': 3}}`.

## Funkcja pomocnicza, która zgłasza błąd

Ponieważ `raise` działa z dowolnej głębokości, sprawdzanie „czy istnieje” możesz wynieść do funkcji
i wywoływać w pierwszej linii każdego endpointu:

```python
def find_note_or_404(notes: dict[int, str], note_id: int) -> str:
    if note_id not in notes:
        raise HTTPException(
            status_code=404, detail=f"Notatka {note_id} nie istnieje"
        )
    return notes[note_id]
```

Wyjątek z `find_note_or_404` przerwie także endpoint, który ją wywołał — kod pod wywołaniem wykona się
tylko dla istniejącej notatki. Taką funkcję przetestujesz bez HTTP, przez `pytest.raises`:

```python
import pytest

with pytest.raises(HTTPException) as error:
    find_note_or_404({}, 3)
error.value.status_code   # 404
error.value.detail        # 'Notatka 3 nie istnieje'
```

## 422, 404 czy 409? Kto i kiedy sprawdza

Weź sprzedaż biletów: model zamówienia wymaga dodatniej liczby biletów, a endpoint najpierw szuka wydarzenia
(404), potem sprawdza wolne miejsca (409):

```python
from pydantic import BaseModel, Field


class TicketOrder(BaseModel):
    quantity: int = Field(gt=0)


events = {1: {"name": "Koncert", "seats_left": 3}}


@app.post(
    "/events/{event_id}/tickets", status_code=status.HTTP_201_CREATED
)
def buy_tickets(event_id: int, order: TicketOrder):
    event = events.get(event_id)
    if event is None:
        raise HTTPException(
            status_code=404, detail="Wydarzenie nie istnieje"
        )
    if order.quantity > event["seats_left"]:
        raise HTTPException(
            status_code=409, detail="Za mało wolnych miejsc"
        )
    event["seats_left"] -= order.quantity
    return {
        "event_id": event_id,
        "quantity": order.quantity,
        "seats_left": event["seats_left"]
    }
```

Przy jednym wydarzeniu (id 1, trzy wolne miejsca):

| żądanie | kod | kto i dlaczego |
|---|---|---|
| `POST /events/abc/tickets` `{"quantity": 1}` | 422 | FastAPI: `abc` to nie liczba |
| `POST /events/1/tickets` `{"quantity": 0}` | 422 | FastAPI: model wymaga `quantity > 0` |
| `POST /events/7/tickets` `{"quantity": 0}` | 422 | FastAPI — walidacja jest **przed** Twoim kodem, więc 422 wygrywa z 404 |
| `POST /events/7/tickets` `{"quantity": 1}` | 404 | Twój kod: wydarzenia 7 nie ma |
| `POST /events/1/tickets` `{"quantity": 5}` | 409 | Twój kod: dane poprawne, ale miejsc jest tylko 3 |
| `POST /events/1/tickets` `{"quantity": 2}` | 201 | `{'event_id': 1, 'quantity': 2, 'seats_left': 1}` |

Reguła na co dzień: **422** — żądanie jest złe niezależnie od stanu serwera; **404** — nie ma zasobu, o który
chodzi; **409** — żądanie samo w sobie jest dobre, ale nie pasuje do tego, co jest teraz na serwerze.

## Własne wyjątki i `exception_handler` (dla ciekawych)

Gdy logika biznesowa zgłasza własne wyjątki (moduł 03), możesz zamienić je na odpowiedzi HTTP w jednym
miejscu, zamiast łapać je w każdym endpoincie:

```python
from fastapi import Request
from fastapi.responses import JSONResponse


class SoldOutError(Exception):
    pass


@app.exception_handler(SoldOutError)
def sold_out_handler(request: Request, error: SoldOutError):
    return JSONResponse(status_code=409, content={"detail": str(error)})
```

Teraz każdy endpoint, który zgłosi `SoldOutError("Brak biletów na koncert")`, odpowie 409
`{'detail': 'Brak biletów na koncert'}`.

## Typowe błędy

**`return` zamiast `raise`** — wyjątek zwrócony jak zwykła wartość trafia do klienta jako dane, z kodem 200:

```python
return HTTPException(status_code=404, detail="Nie ma")
# ❌ 200 {'status_code': 404, 'detail': 'Nie ma', 'headers': None}
raise HTTPException(status_code=404, detail="Nie ma")
# ✅ 404 {'detail': 'Nie ma'}
```

**Brak `status_code` przy tworzeniu** — FastAPI nie zgaduje, że `POST` coś tworzy:

```python
# ❌ odpowiada 200
@app.post("/notes")
# ✅ odpowiada 201
@app.post("/notes", status_code=status.HTTP_201_CREATED)
```

**Zmiana stanu przed sprawdzeniem** — błąd zgłoszony po fakcie nie cofa tego, co już się stało:

```python
event["seats_left"] -= order.quantity
# ❌ wyjątek poleci, ale seats_left zostaje ujemne
if event["seats_left"] < 0:
    raise HTTPException(
        status_code=409, detail="Za mało wolnych miejsc"
    )
```

```python
if order.quantity > event["seats_left"]:   # ✅ najpierw sprawdź…
    raise HTTPException(
        status_code=409, detail="Za mało wolnych miejsc"
    )
event["seats_left"] -= order.quantity      # …potem zmieniaj
```

**422 dla reguły biznesowej** — 422 znaczy „złe dane”, a tu dane są dobre, tylko stan na to nie pozwala:

```python
# ❌
raise HTTPException(status_code=422, detail="Za mało wolnych miejsc")
# ✅
raise HTTPException(status_code=409, detail="Za mało wolnych miejsc")
```

## Zadanie

Zbuduj portfel z kontami. Modele `AccountIn`, `Amount` i `Account` są gotowe w starterze. Kwoty i salda
to liczby całkowite w groszach (`5000` = 50 zł) — tak unikasz błędów zaokrągleń floatów.

1. **`get_account_or_404(accounts, account_id)`** — zwraca konto ze słownika `accounts` (klucz to id).
   Jeśli go nie ma, zgłasza `HTTPException` z kodem 404 i `detail` `"Konto {account_id} nie istnieje"`,
   np. `"Konto 7 nie istnieje"`. Użyj jej we wszystkich endpointach z `{account_id}`.
2. **`POST /accounts`** — body `AccountIn` (`owner`: 1–50 znaków) → **201** i nowe konto
   `{"id": 1, "owner": "Ala", "balance": 0}`. Id nadawaj kolejno od 1 (`next(ids)` w starterze) — numery
   usuniętych kont nie wracają: po usunięciu konta 2 kolejne dostaje 3. Pusty, za długi albo brakujący
   `owner` → 422.
3. **`GET /accounts/{account_id}`** → 200 i konto; nieistniejące → 404 (jak w punkcie 1); `abc` → 422.
4. **`POST /accounts/{account_id}/deposit`** — body `Amount` (`amount`: liczba całkowita > 0) → 200
   i konto z saldem powiększonym o `amount`. Nieistniejące konto → 404.
5. **`POST /accounts/{account_id}/withdraw`** — body `Amount` → 200 i konto z saldem pomniejszonym
   o `amount`; wypłata całego salda jest dozwolona. Jeśli `amount` jest większe niż saldo → **409**
   z `detail` `"Brak środków na koncie"`, a saldo się nie zmienia. Nieistniejące konto → 404.
6. **`DELETE /accounts/{account_id}`** → **204** bez treści, a konto znika (kolejne `GET` → 404).
   Jeśli saldo nie jest zerem → **409** z `detail` `"Nie można usunąć konta z niezerowym saldem"`,
   a konto zostaje. Nieistniejące konto → 404.

W punktach 4 i 5 kwota `0`, ujemna, ułamkowa albo tekstowa → 422 — także dla nieistniejącego konta,
bo walidacja jest przed Twoim kodem. Odpowiedzi z kontem zwracaj przez `response_model=Account`.
