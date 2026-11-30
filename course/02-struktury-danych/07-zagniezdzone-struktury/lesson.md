# Zagnieżdżone struktury danych

Prawdziwe dane rzadko są płaską listą liczb. Odpowiedź z API, plik konfiguracyjny czy eksport
zamówień to zwykle **słowniki z listami w środku, a w listach kolejne słowniki**. Ta lekcja nie
wprowadza nowych typów — uczy poruszać się po tych, które już znasz, kiedy są w siebie wsadzone.

```python
library = {
    "name": "Biblioteka Miejska",
    "books": [
        {"title": "Lalka", "author": "Prus", "year": 1890,
         "tags": ["powieść", "klasyka"]},
        {"title": "Solaris", "author": "Lem", "year": 1961,
         "tags": ["sf"]},
        {"title": "Cyberiada", "author": "Lem", "year": 1965,
         "tags": ["sf", "humor"]},
    ],
}
```

Dane w dokładnie takim kształcie zwraca większość API i plików JSON — w module 06 wczytasz je
funkcją `json.load`. Tu pracujemy już na gotowych słownikach i listach.

## Dostęp krok po kroku

Każdy kolejny nawias schodzi o jeden poziom w głąb. Rozbierz na części
`library["books"][1]["tags"][0]`:

| krok | wyrażenie | wynik | typ |
|---|---|---|---|
| 1 | `library["books"]` | lista trzech książek | `list` |
| 2 | `library["books"][1]` | `{"title": "Solaris", ...}` | `dict` |
| 3 | `library["books"][1]["tags"]` | `['sf']` | `list` |
| 4 | `library["books"][1]["tags"][0]` | `'sf'` | `str` |

Zasada: **na liście** używasz indeksu (`[1]`), **na słowniku** — klucza (`["tags"]`). Gdy nie wiesz,
co masz w ręku, sprawdź `type(...)` albo wypisz wartość.

Długie łańcuchy nawiasów łatwiej czytać, gdy pośrednie poziomy dostaną nazwy:

```python
books = library["books"]
solaris = books[1]
solaris["tags"][0]    # 'sf'
```

## Opcjonalne klucze

Gdy klucza może nie być, `get` z wartością domyślną chroni przed `KeyError` — także przy kilku
poziomach naraz, jeśli domyślną wartością jest pusty słownik albo pusta lista:

```python
book = books[0]
book["publisher"]                        # KeyError: 'publisher'
book.get("publisher")                    # None
book.get("publisher", {}).get("city")
# None — drugi get działa na pustym słowniku
book.get("tags", [])                     # ['powieść', 'klasyka']
```

## Przechodzenie pętlą i agregowanie

Lista słowników to „tabela”: każdy słownik to wiersz, a klucze to kolumny.

```python
for book in books:
    print(book["title"], book["year"])
    # Lalka 1890, Solaris 1961, Cyberiada 1965

[book["title"] for book in books if book["year"] > 1900]
# ['Solaris', 'Cyberiada']
sum(book["year"] for book in books)
# 5816
```

Gdy w każdym wierszu siedzi jeszcze lista, potrzebna jest **pętla w pętli** — zewnętrzna po książkach,
wewnętrzna po tagach jednej książki:

```python
tag_counts = {}
for book in books:
    for tag in book["tags"]:
        tag_counts[tag] = tag_counts.get(tag, 0) + 1
# {'powieść': 1, 'klasyka': 1, 'sf': 2, 'humor': 1}

all_tags = set()
for book in books:
    all_tags.update(book["tags"])
sorted(all_tags)    # ['humor', 'klasyka', 'powieść', 'sf']
```

## Grupowanie — słownik list krok po kroku

Bardzo częste zadanie: „dla każdego autora — lista jego tytułów”. Klucz to autor, a wartość to lista,
którą trzeba **utworzyć przy pierwszym spotkaniu** autora i potem już tylko uzupełniać:

```python
by_author = {}
for book in books:
    author = book["author"]
    if author not in by_author:
        by_author[author] = []           # pierwszy raz — pusta lista
    by_author[author].append(book["title"])
```

| obrót | `author` | czy klucz już był? | `by_author` po obrocie |
|---|---|---|---|
| 1 | `"Prus"` | nie — tworzymy `[]` | `{'Prus': ['Lalka']}` |
| 2 | `"Lem"` | nie — tworzymy `[]` | `{'Prus': ['Lalka'], 'Lem': ['Solaris']}` |
| 3 | `"Lem"` | tak — tylko `append` | `{'Prus': ['Lalka'], 'Lem': ['Solaris', 'Cyberiada']}` |

Jeśli wartości w grupie nie mogą się powtarzać, zamiast listy użyj zbioru (`set()` i `add`),
a na końcu zamień zbiory na posortowane listy — choćby przez dict comprehension:
`{key: sorted(values) for key, values in groups.items()}`.

## Indeks i sortowanie

Szukanie książki po tytule w liście wymaga przejścia całej listy. Słownik zbudowany raz („indeks”)
znajduje ją od razu:

```python
books_by_title = {book["title"]: book for book in books}
books_by_title["Solaris"]["year"]    # 1961
```

Listę słowników sortujesz tak jak każdą inną — klucz wyciąga pole, według którego sortujesz:

```python
def by_year(book):
    return book["year"]

[book["title"] for book in sorted(books, key=by_year, reverse=True)]
# ['Cyberiada', 'Solaris', 'Lalka']
min(books, key=by_year)["title"]     # 'Lalka'
```

## Kopia płytka to za mało

`books.copy()` kopiuje tylko listę — słowniki w środku są **wspólne** dla oryginału i kopii:

```python
books_copy = books.copy()
books_copy[0]["year"] = 2000
books[0]["year"]                     # 2000 — oryginał też się zmienił!
```

Jeśli chcesz zmienić dane, nie psując oryginału, buduj nowe słowniki (`dict(book)` kopiuje jeden
słownik) albo zrób pełną kopię przez `copy.deepcopy(books)` (wymaga `import copy`). Najprościej
jednak w ogóle nie zmieniać danych wejściowych, tylko budować z nich nowy wynik.

## Typowe błędy

**Pętla na złym poziomie** — pętla po słowniku daje jego klucze, a nie listę ze środka:

```python
for book in library:           # ❌ book to kolejno "name" i "books"
    ...
for book in library["books"]:  # ✅ każdy book to słownik z jedną książką
    ...
```

**Nawiasy dla klucza, którego może nie być:**

```python
book["publisher"]["city"]                  # ❌ KeyError: 'publisher'
book.get("publisher", {}).get("city")      # ✅ None
```

**Zmiana „kopii”, która dzieli słowniki z oryginałem:**

```python
updated = books.copy()
updated[0]["year"] = 2000       # ❌ zmienia też books[0]
first = dict(books[0])
first["year"] = 2000            # ✅ nowy słownik — books[0] bez zmian
```

**Grupa tworzona od nowa przy każdym elemencie** — wcześniejsze wartości przepadają:

```python
# ❌ dla Lema zostaje tylko 'Cyberiada'
by_author[author] = [book["title"]]
# ✅ pustą listę tworzysz tylko raz
if author not in by_author:
    by_author[author] = []
by_author[author].append(book["title"])
```

**Zmiana danych wejściowych „przy okazji”** — wywołujący nie spodziewa się, że funkcja licząca coś
z danych je zmieni:

```python
def tag_list(books):
    for book in books:
        # ❌ sortuje listy w danych wywołującego
        book["tags"].sort()
    ...

def tag_list(books):
    for book in books:
        # ✅ nowa lista, dane bez zmian
        tags = sorted(book["tags"])
    ...
```

## Zadanie

Sklep internetowy trzyma zamówienia jako listę słowników. Każde zamówienie ma klucze `"id"`,
`"customer"` i `"items"`, a każda pozycja w `"items"` — klucze `"product"`, `"price"` i `"qty"`.
Testy korzystają głównie z tych danych (w komunikatach nazywają się `orders`):

```python
orders = [
    {
        "id": 1,
        "customer": "ala",
        "items": [
            {"product": "kawa", "price": 25.0, "qty": 2},
            {"product": "herbata", "price": 12.5, "qty": 1},
        ],
    },
    {"id": 2, "customer": "bartek",
     "items": [{"product": "kawa", "price": 24.0, "qty": 1}]},
    {"id": 3, "customer": "ala", "items": []},
    {
        "id": 4,
        "customer": "celina",
        "items": [
            {"product": "herbata", "price": 12.5, "qty": 2},
            {"product": "ciastka", "price": 8.99, "qty": 3},
        ],
    },
    {"id": 5, "customer": "bartek",
     "items": [{"product": "kawa", "price": 24.0, "qty": 2}]},
]
```

Napisz trzy funkcje. Żadna nie może zmieniać danych, które dostaje — ani listy, ani słowników w środku.

1. **`order_total(order)`** — wartość jednego zamówienia: suma `price * qty` wszystkich pozycji.
   `order_total(orders[0])` → `62.5`, `order_total(orders[3])` → `51.97`, zamówienie bez pozycji → `0.0`.
   - Pozycja z `qty` mniejszym niż 1 → `ValueError`.
   - Brak wymaganego klucza (np. zamówienie bez `"items"` albo pozycja bez `"price"`) → `KeyError` —
     zgłosi go samo odczytanie przez nawiasy kwadratowe.
   - Argument, który nie jest słownikiem → `TypeError`.
2. **`totals_by_customer(orders)`** — słownik: klient → łączna wartość wszystkich jego zamówień.
   Dla danych powyżej: `{"ala": 62.5, "bartek": 72.0, "celina": 51.97}`.
   - Klient, którego zamówienia są puste, też trafia do wyniku — z wartością `0.0`.
   - Licz wartości funkcją `order_total`, więc zła ilość w którejkolwiek pozycji → `ValueError`.
   - Pusta lista → `{}`; argument, który nie jest listą (np. pojedyncze zamówienie) → `TypeError`.
3. **`customers_by_product(orders)`** — słownik: produkt → **posortowana alfabetycznie** lista klientów,
   którzy go kupili, bez powtórzeń. Dla danych powyżej:
   `{"kawa": ["ala", "bartek"], "herbata": ["ala", "celina"], "ciastka": ["celina"]}`.
   - Produkty pojawiają się w wyniku tylko wtedy, gdy ktoś je kupił — same puste zamówienia dają `{}`.
   - Pusta lista → `{}`; argument, który nie jest listą → `TypeError`.
