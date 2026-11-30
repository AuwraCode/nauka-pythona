# JSON

JSON (*JavaScript Object Notation*) to tekstowy format danych, którym rozmawiają ze sobą programy:
odpowiedzi API (w module o FastAPI zobaczysz go na co dzień), pliki konfiguracyjne, zapisany stan aplikacji.
Jest czytelny dla człowieka i bardzo przypomina słowniki i listy Pythona.

```json
{
  "title": "Lalka",
  "year": 1890,
  "available": true,
  "rating": null,
  "tags": ["powieść", "klasyka"]
}
```

Reguły są ścisłe: klucze i napisy **zawsze w cudzysłowach** (`"`, nigdy `'`), żadnego przecinka po ostatnim
elemencie, żadnych komentarzy.

## Typy JSON-a i Pythona

| JSON | Python | przykład w JSON-ie |
|---|---|---|
| obiekt | `dict` | `{"title": "Lalka"}` |
| tablica | `list` | `["powieść", "klasyka"]` |
| napis | `str` | `"Lalka"` |
| liczba | `int` albo `float` | `1890`, `4.5` |
| `true` / `false` | `True` / `False` | `true` |
| `null` | `None` | `null` |

## Napis ↔ dane: `json.dumps()` i `json.loads()`

```python
import json

book = {"title": "Lalka", "year": 1890, "available": True,
        "rating": None, "tags": ["powieść", "klasyka"]}
text = json.dumps(book)   # napis z JSON-em
print(text)
# {"title": "Lalka", "year": 1890, "available": true,
#  "rating": null, "tags": ["powieść", "klasyka"]}
back = json.loads(text)   # z powrotem słownik
back == book              # True
```

Zwróć uwagę na `powieść`: domyślnie `dumps` zamienia każdy znak spoza ASCII na kod `\uXXXX`.
To nadal poprawny JSON, ale nieczytelny dla człowieka. Dwa argumenty robią z niego porządny plik:

```python
print(json.dumps(book, ensure_ascii=False, indent=2))
```

```json
{
  "title": "Lalka",
  "year": 1890,
  "available": true,
  "rating": null,
  "tags": [
    "powieść",
    "klasyka"
  ]
}
```

`ensure_ascii=False` zostawia polskie litery, a `indent=2` dzieli wynik na linie z wcięciem o 2 spacje.

## Plik ↔ dane: `json.dump()` i `json.load()`

Wersje bez `s` na końcu pracują z otwartym plikiem — `s` znaczy *string*, czyli napis:

```python
from pathlib import Path

books = [{"title": "Lalka", "year": 1890},
         {"title": "Solaris", "year": 1961}]
path = Path("ksiazki.json")

with open(path, "w", encoding="utf-8") as file:
    json.dump(books, file, ensure_ascii=False, indent=2)

with open(path, encoding="utf-8") as file:
    loaded = json.load(file)
    # [{'title': 'Lalka', 'year': 1890},
    #  {'title': 'Solaris', 'year': 1961}]
```

Standard JSON-a to UTF-8, więc i tu każde `open()` dostaje `encoding="utf-8"`.

## Co się zmienia w drodze tam i z powrotem

JSON ma mniej typów niż Python, więc nie każda wartość wraca w tej samej postaci:

```python
data = {"id": 7, "size": (3, 4), 2026: "rok"}
text = json.dumps(data)   # '{"id": 7, "size": [3, 4], "2026": "rok"}'
back = json.loads(text)   # {'id': 7, 'size': [3, 4], '2026': 'rok'}
back == data              # False
```

| w Pythonie | w JSON-ie | po wczytaniu |
|---|---|---|
| `"id": 7` | `"id": 7` | `'id': 7` — bez zmian |
| `"size": (3, 4)` | `"size": [3, 4]` | `'size': [3, 4]` — krotka stała się listą |
| `2026: "rok"` | `"2026": "rok"` | `'2026': 'rok'` — klucz w JSON-ie to zawsze napis |

## Typy, których JSON nie zna

Zbioru, ścieżki `Path` czy obiektu własnej klasy nie da się zapisać wprost:

```python
json.dumps({"tags": {"vip", "praca"}})
# TypeError: Object of type set is not JSON serializable
```

Takie wartości zamieniasz samodzielnie, zanim trafią do `dumps`: zbiór na listę (najlepiej posortowaną —
kolejność w zbiorze bywa różna, a plik powinien wychodzić zawsze taki sam), `Path` na `str(path)`.
Po wczytaniu zamieniasz je z powrotem: `set(lista)`, `Path(napis)`.

Jest też argument `default` — funkcja, którą `dumps` wywoła dla każdej nieznanej wartości:
`json.dumps({"tags": {"b", "a"}}, default=sorted)` → `'{"tags": ["a", "b"]}'`.

## Własne klasy: słownik jako pośrednik

Obiekt dataclass zamienisz na słownik funkcją `asdict()`, a słownik na obiekt — rozpakowując go
operatorem `**` (pamiętasz `**kwargs` z modułu o funkcjach):

```python
from dataclasses import asdict, dataclass, field

@dataclass
class Book:
    title: str
    year: int
    tags: list[str] = field(default_factory=list)

lalka = Book("Lalka", 1890, ["powieść"])
json.dumps(lalka)
# TypeError: Object of type Book is not JSON serializable
text = json.dumps(asdict(lalka), ensure_ascii=False)
# '{"title": "Lalka", "year": 1890, "tags": ["powieść"]}'
Book(**json.loads(text))
# Book(title='Lalka', year=1890, tags=['powieść'])
```

`Book(**data)` działa tylko wtedy, gdy klucze słownika idealnie pasują do pól klasy. Dane z pliku bywają
jednak niekompletne albo mają coś ekstra:

```python
Book(**{"title": "Lalka", "year": 1890, "isbn": "123"})
# TypeError: ... unexpected keyword argument 'isbn'
Book(**{"title": "Lalka"})
# TypeError: ... missing 1 required positional argument: 'year'
```

Dlatego przy wczytywaniu lepiej napisać własną funkcję, która sprawdzi wymagane klucze, zgłosi czytelny
`ValueError` i weźmie ze słownika tylko to, co zna.

## Błędne dane: `json.JSONDecodeError`

Niepoprawny tekst kończy się wyjątkiem `json.JSONDecodeError` z numerem linii i kolumny:

```python
json.loads('{"title": "Lalka",}')
# Illegal trailing comma before end of object:
# line 1 column 18 (char 17)
json.loads("{'title': 'Lalka'}")
# Expecting property name enclosed in double quotes:
# line 1 column 2 (char 1)
json.loads("")
# Expecting value: line 1 column 1 (char 0) — pusty plik to też błąd
```

`JSONDecodeError` dziedziczy po `ValueError` (`issubclass(json.JSONDecodeError, ValueError)` → `True`),
więc `except ValueError` złapie go razem z innymi błędami wartości.

Poprawny JSON nie musi jednak mieć oczekiwanego kształtu: `json.loads('{"title": "Lalka"}')` zwróci słownik,
choć program czekał na listę. Taki przypadek trzeba sprawdzić samodzielnie — przez `isinstance(data, list)`.

## Zapis bez niespodzianek

`json.dump` zapisuje wynik kawałek po kawałku. Gdy w połowie trafi na wartość, której nie umie zapisać,
w pliku zostaje połowa danych — a tryb `"w"` zdążył już skasować poprzednią zawartość:

```python
with open(Path("polowa.json"), "w", encoding="utf-8") as file:
    json.dump([{"title": "Lalka"},
               {"title": "Solaris", "tags": {"sf"}}], file)
# TypeError: Object of type set is not JSON serializable
# polowa.json: '[{"title": "Lalka"}, {"title": "Solaris", "tags": '
```

Bezpieczna kolejność: najpierw przygotuj całe dane (zamień obiekty na słowniki, zbiory na listy), dopiero
potem otwórz plik. Dwie inne przydatne rzeczy przy zapisie stanu programu:

- brakujące foldery utworzy `path.parent.mkdir(parents=True, exist_ok=True)`,
- przy pierwszym uruchomieniu pliku jeszcze nie ma — to normalna sytuacja, a nie błąd, więc
  zamiast `FileNotFoundError` można wtedy zacząć od pustych danych (`if not path.exists(): ...`).

## Typowe błędy

**`dump` zamiast `dumps`** — `dump` potrzebuje pliku, a napis zwraca tylko `dumps`:

```python
# ❌ TypeError: dump() missing 1 required positional argument: 'fp'
text = json.dump(data)
# ✅ napis; do pliku: json.dump(data, file)
text = json.dumps(data)
```

**Brak `ensure_ascii=False`** — plik jest poprawny, ale polskie litery zamieniają się w kody:

```python
print(json.dumps("Zażółć"))                       # ❌ "Zażółć"
print(json.dumps("Zażółć", ensure_ascii=False))   # ✅ "Zażółć"
```

**Liczby jako klucze po wczytaniu** — w JSON-ie klucz zawsze jest napisem:

```python
scores = json.loads(json.dumps({1: 90}))
scores[1]     # ❌ KeyError: 1
scores["1"]   # ✅ 90
```

**Zbiór prosto do JSON-a** — `set` nie ma odpowiednika w JSON-ie:

```python
# ❌ TypeError
json.dumps({"tags": {"sf", "klasyka"}})
# ✅ '{"tags": ["klasyka", "sf"]}'
json.dumps({"tags": sorted({"sf", "klasyka"})})
```

**Otwieranie pliku przed przygotowaniem danych** — błąd w trakcie `dump` zostawia uszkodzony plik:

```python
with open(path, "w", encoding="utf-8") as file:
    # ❌ gdy books zawiera zły element, stary plik już zniknął
    json.dump([asdict(book) for book in books], file)
# ✅ najpierw konwersja — tu poleci ewentualny błąd
data = [asdict(book) for book in books]
with open(path, "w", encoding="utf-8") as file:
    json.dump(data, file)
```

## Zadanie: kontakty w pliku JSON

Książka adresowa trzyma kontakty jako obiekty klasy `Contact` — jest już gotowa w kodzie startowym:

```python
@dataclass
class Contact:
    name: str
    phone: str
    tags: set[str] = field(default_factory=set)
```

Testy korzystają z dwóch przykładowych kontaktów:

```python
LUKASZ = Contact("Łukasz Żak", "+48 600 100 200",
                 {"vip", "praca", "żeglarstwo"})
ANNA = Contact("Anna Nowak", "512 345 678")
```

1. **`contact_to_dict(contact)`** — zamienia kontakt na słownik z kluczami w kolejności `"name"`, `"phone"`,
   `"tags"`, przy czym tagi to **posortowana lista**:
   `contact_to_dict(LUKASZ)` → `{"name": "Łukasz Żak", "phone": "+48 600 100 200", "tags": ["praca", "vip", "żeglarstwo"]}`,
   `contact_to_dict(ANNA)` → `{"name": "Anna Nowak", "phone": "512 345 678", "tags": []}`.
   Argument, który nie jest obiektem `Contact` (np. słownik albo `None`) → `TypeError`.
2. **`contact_from_dict(data)`** — operacja odwrotna: tworzy `Contact` ze słownika, tagi zamienia na zbiór.
   - Brak klucza `"tags"` → pusty zbiór; nieznane klucze (np. `"email"`) pomiń.
   - Brak `"name"` albo `"phone"` → `ValueError`.
   - `data`, które nie jest słownikiem (np. `None`, napis, lista) → `TypeError`.
3. **`save_contacts(path, contacts)`** — zapisuje listę kontaktów jako tablicę JSON (każdy kontakt w postaci
   z `contact_to_dict`) przez `json.dump(..., ensure_ascii=False, indent=2)` i zwraca liczbę zapisanych kontaktów.
   - Brakujące foldery w ścieżce utwórz (`tmp_path / "dane" / "2026" / "kontakty.json"` musi zadziałać).
   - Istniejący plik nadpisz. Pusta lista → plik z `[]`.
   - Element listy, który nie jest `Contact` → `TypeError`, a istniejący plik **zostaje bez zmian** —
     zamień wszystkie kontakty na słowniki, zanim otworzysz plik.
   - `path` inne niż `Path` → `TypeError`.

   Po `save_contacts(path, [LUKASZ, ANNA])` plik wygląda dokładnie tak:

   ```json
   [
     {
       "name": "Łukasz Żak",
       "phone": "+48 600 100 200",
       "tags": [
         "praca",
         "vip",
         "żeglarstwo"
       ]
     },
     {
       "name": "Anna Nowak",
       "phone": "512 345 678",
       "tags": []
     }
   ]
   ```
4. **`load_contacts(path)`** — wczytuje plik i zwraca listę obiektów `Contact` (przez `contact_from_dict`),
   tak że `load_contacts` po `save_contacts(path, [LUKASZ, ANNA])` zwraca `[LUKASZ, ANNA]`.
   - Brak pliku → `[]` (program uruchamia się pierwszy raz).
   - Niepoprawny JSON, także pusty plik → `ValueError` (`json.JSONDecodeError` dziedziczy po `ValueError`).
   - Poprawny JSON, który nie jest tablicą (np. pojedynczy obiekt albo napis) → `ValueError`.
   - Element bez `"name"` albo `"phone"` → `ValueError`, element, który nie jest obiektem JSON → `TypeError`
     (oba zgłosi `contact_from_dict`).
   - `path` inne niż `Path` → `TypeError`.
