# SELECT: wybieranie i sortowanie danych

Relacyjna baza danych trzyma dane w **tabelach**. Tabela ma stałe **kolumny** (każda ma nazwę i typ)
i dowolnie wiele **wierszy** — po jednym na rekord. Z bazą rozmawia się językiem **SQL**: mówisz,
*co* chcesz dostać, a baza sama decyduje, *jak* to znaleźć.

W tym module używamy **SQLite** — bazy, która mieści się w jednym pliku (albo w pamięci) i jest
wbudowana w Pythona jako moduł `sqlite3`. Nic nie trzeba instalować.

W przykładach z tej lekcji występuje tabela `products`:

| id | name | category | price | stock |
|---|---|---|---|---|
| 1 | Klawiatura | akcesoria | 149.0 | 12 |
| 2 | Mysz | akcesoria | 59.9 | 40 |
| 3 | Monitor 24 cale | monitory | 699.0 | 5 |
| 4 | Kabel HDMI | akcesoria | 29.9 | NULL |
| 5 | Laptop | komputery | 3999.0 | 3 |
| 6 | Monitor 27 cali | monitory | 1199.0 | 0 |
| 7 | Słuchawki | audio | 249.0 | 8 |

`NULL` w kolumnie `stock` znaczy „brak wartości” — stan magazynu jest nieznany.

## sqlite3 w pigułce

Tak przygotujesz bazę z powyższą tabelą (tworzenie tabel i `INSERT` omawia lekcja 04,
a moduł `sqlite3` dokładniej — lekcja 05):

```python
import sqlite3

# baza w pamięci — znika po zamknięciu połączenia
conn = sqlite3.connect(":memory:")
conn.execute("""
    CREATE TABLE products (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        price REAL NOT NULL,
        stock INTEGER
    )
""")
conn.executemany(
    "INSERT INTO products (name, category, price, stock) "
    "VALUES (?, ?, ?, ?)",
    [
        ("Klawiatura", "akcesoria", 149.0, 12),
        ("Mysz", "akcesoria", 59.9, 40),
        ("Monitor 24 cale", "monitory", 699.0, 5),
        ("Kabel HDMI", "akcesoria", 29.9, None),
        ("Laptop", "komputery", 3999.0, 3),
        ("Monitor 27 cali", "monitory", 1199.0, 0),
        ("Słuchawki", "audio", 249.0, 8),
    ],
)
conn.commit()
```

Zapytanie wykonujesz metodą `conn.execute(sql, parametry)`. Wynik odbierasz przez `fetchall()`
(lista krotek — każda krotka to jeden wiersz) albo `fetchone()` (jeden wiersz albo `None`):

```python
cursor = conn.execute(
    "SELECT name, price FROM products WHERE price < ?", (100,)
)
cursor.fetchall()   # [('Mysz', 59.9), ('Kabel HDMI', 29.9)]

conn.execute("SELECT name FROM products WHERE id = ?", (3,)).fetchone()
# ('Monitor 24 cale',)
conn.execute("SELECT name FROM products WHERE id = ?", (99,)).fetchone()
# None — brak wiersza
```

Znak `?` to **placeholder**: miejsce na wartość, którą podajesz osobno, w krotce — kolejne `?`
dostają kolejne elementy. Krotka z jednym elementem wymaga przecinka: `(3,)`. Wartości
**zawsze** przekazuj w ten sposób, a nie wklejaj ich f-stringiem do treści zapytania — powód
zobaczysz w sekcji „Typowe błędy”, a szczegóły w lekcji 05.

Nawet gdy wybierasz jedną kolumnę, każdy wiersz jest krotką. Listę samych wartości zbudujesz
przez list comprehension:

```python
rows = conn.execute(
    "SELECT name FROM products WHERE category = ?", ("monitory",)
).fetchall()
rows                    # [('Monitor 24 cale',), ('Monitor 27 cali',)]
[row[0] for row in rows]   # ['Monitor 24 cale', 'Monitor 27 cali']
```

## SELECT — które kolumny

Po `SELECT` wymieniasz kolumny (albo `*` — wszystkie), po `FROM` — tabelę. Zamiast kolumny
możesz podać wyrażenie i nadać mu nazwę przez `AS`:

```sql
SELECT name, ROUND(price * 1.23, 2) AS gross
FROM products
WHERE category = 'monitory'
-- [('Monitor 24 cale', 859.77), ('Monitor 27 cali', 1474.77)]
```

Słowa kluczowe SQL (`SELECT`, `FROM`…) można pisać małymi literami, ale zwyczajowo pisze się je
wielkimi. Napisy w SQL zapisuje się w **apostrofach**: `'monitory'`. `--` zaczyna komentarz.

## WHERE — które wiersze

`WHERE` zostawia tylko wiersze, dla których warunek jest prawdziwy:

| warunek | znaczenie |
|---|---|
| `price = 59.9`, `price <> 59.9` | równe, różne (zamiast `<>` można pisać `!=`) |
| `price < 100`, `price >= 100` | porównania |
| `price BETWEEN 100 AND 700` | od 100 do 700, **oba końce włącznie** |
| `category IN ('audio', 'monitory')` | jedna z wartości z listy |
| `name LIKE 'Monitor%'` | pasuje do wzorca (niżej) |
| `stock IS NULL`, `stock IS NOT NULL` | brak wartości / jest wartość |

Warunki łączysz przez `AND`, `OR` i `NOT`:

```python
conn.execute(
    "SELECT name FROM products WHERE category = ? AND price < ?",
    ("akcesoria", 100)
).fetchall()
# [('Mysz',), ('Kabel HDMI',)]
```

### AND przed OR — krok po kroku

`AND` wiąże mocniej niż `OR` (jak mnożenie i dodawanie). Chcesz monitory i sprzęt audio tańsze
niż 500 zł:

```sql
WHERE category = 'monitory' OR category = 'audio' AND price < 500
```

SQL czyta to jako `category = 'monitory' OR (category = 'audio' AND price < 500)`:

| wiersz | `category = 'monitory'` | `category = 'audio' AND price < 500` | wynik `OR` |
|---|---|---|---|
| Monitor 24 cale (699) | tak | nie | **tak** |
| Monitor 27 cali (1199) | tak | nie | **tak** |
| Słuchawki (249) | nie | tak | **tak** |
| Laptop (3999) | nie | nie | nie |
| akcesoria (3 wiersze) | nie | nie | nie |

Dostajesz drogie monitory, których nie chcesz. Nawias zmienia kolejność:

```sql
WHERE (category = 'monitory' OR category = 'audio') AND price < 500
-- tylko Słuchawki
WHERE category IN ('monitory', 'audio') AND price < 500
-- to samo, krócej
```

### LIKE — wzorce

W `LIKE` znak `%` oznacza dowolny ciąg znaków (także pusty), a `_` — dokładnie jeden znak:

```sql
SELECT name FROM products WHERE name LIKE 'monitor%'
-- oba monitory
SELECT name FROM products WHERE name LIKE 'm___'
-- 'Mysz' (m + trzy znaki)
```

W SQLite `LIKE` nie rozróżnia wielkości liter, ale **tylko dla liter A–Z** — `'Ł'` i `'ł'` to dla
niego różne znaki. Zwykłe `=` zawsze porównuje dokładnie: `'mysz' = 'Mysz'` jest fałszem.
Wzorzec, tak jak każdą wartość, możesz podać przez `?`: `WHERE name LIKE ?` z parametrem `("M%",)`.

## NULL — brak wartości

`NULL` nie jest zerem ani pustym napisem, tylko „nie wiadomo”. Każde porównanie z `NULL`
(nawet `NULL = NULL`) daje „nie wiadomo”, a `WHERE` przepuszcza tylko „tak”:

```sql
SELECT name FROM products WHERE stock = NULL    -- [] — nigdy nie działa
SELECT name FROM products WHERE stock IS NULL   -- [('Kabel HDMI',)]
SELECT name FROM products WHERE stock <> 0
-- 5 wierszy: bez Monitora 27 cali (0) i bez Kabla HDMI (NULL)
```

Ostatni przykład pokazuje pułapkę: wiersz z `NULL` nie spełnia ani `stock = 0`, ani `stock <> 0`.
W Pythonie `NULL` z bazy zamienia się w `None`.

## ORDER BY — sortowanie

Bez `ORDER BY` baza **nie gwarantuje** żadnej kolejności wierszy — dziś może zwrócić je
w kolejności wstawiania, jutro inaczej. Jeśli kolejność ma znaczenie, zawsze ją podaj:

```sql
-- od najdroższego (DESC), domyślnie ASC
SELECT name, price FROM products ORDER BY price DESC
```

Możesz sortować po kilku kolumnach — druga rozstrzyga remisy w pierwszej:

```sql
SELECT category, name, price FROM products ORDER BY category, price DESC
```

| category | name | price |
|---|---|---|
| akcesoria | Klawiatura | 149.0 |
| akcesoria | Mysz | 59.9 |
| akcesoria | Kabel HDMI | 29.9 |
| audio | Słuchawki | 249.0 |
| komputery | Laptop | 3999.0 |
| monitory | Monitor 27 cali | 1199.0 |
| monitory | Monitor 24 cale | 699.0 |

W SQLite `NULL` jest mniejszy od każdej wartości: `ORDER BY stock` zaczyna od Kabla HDMI
(`NULL`), a `ORDER BY stock DESC` kończy na nim.

## LIMIT i OFFSET

`LIMIT n` obcina wynik do `n` wierszy, a `OFFSET k` pomija najpierw `k` wierszy — tak działa
stronicowanie:

```sql
SELECT name, price FROM products ORDER BY price DESC
LIMIT 3            -- strona 1
-- [('Laptop', 3999.0), ('Monitor 27 cali', 1199.0),
--  ('Monitor 24 cale', 699.0)]
SELECT name, price FROM products ORDER BY price DESC
LIMIT 3 OFFSET 3   -- strona 2
-- [('Słuchawki', 249.0), ('Klawiatura', 149.0), ('Mysz', 59.9)]
```

`LIMIT` bez `ORDER BY` daje „jakieś” `n` wierszy, a nie „pierwsze `n`”. Uwaga też na wartości
ujemne: w SQLite `LIMIT -1` znaczy „bez limitu” i zwraca **wszystkie** wiersze. Jeśli limit
pochodzi od użytkownika, sprawdź go w Pythonie, zanim trafi do zapytania.

## Kolejność wykonania — krok po kroku

Zapytanie piszesz w kolejności `SELECT … FROM … WHERE … ORDER BY … LIMIT`, ale baza wykonuje
je w innej. Weź zapytanie:

```sql
SELECT name, price
FROM products
WHERE category = 'akcesoria'
ORDER BY price DESC
LIMIT 2
```

| krok | co się dzieje | zostaje |
|---|---|---|
| 1. `FROM products` | bierze wszystkie wiersze tabeli | 7 wierszy |
| 2. `WHERE category = 'akcesoria'` | odrzuca pozostałe kategorie | Klawiatura, Mysz, Kabel HDMI |
| 3. `SELECT name, price` | wybiera kolumny | (Klawiatura, 149.0), (Mysz, 59.9), (Kabel HDMI, 29.9) |
| 4. `ORDER BY price DESC` | sortuje | bez zmian — już od najdroższego |
| 5. `LIMIT 2` | obcina | `[('Klawiatura', 149.0), ('Mysz', 59.9)]` |

`WHERE` działa **przed** sortowaniem i limitem — dlatego `LIMIT 2` wybiera dwa najdroższe
akcesoria, a nie dwa najdroższe produkty w ogóle.

## Typowe błędy

**`= NULL` zamiast `IS NULL`** — porównanie z `NULL` nigdy nie jest prawdziwe:

```sql
SELECT name FROM products WHERE stock = NULL    -- ❌ zawsze pusty wynik
SELECT name FROM products WHERE stock IS NULL   -- ✅ [('Kabel HDMI',)]
```

**Nawias bez przecinka** — `("monitory")` to zwykły napis, a nie krotka, więc sqlite3 traktuje
każdą literę jako osobny parametr:

```python
# ❌ ProgrammingError: ... uses 1, and there are 8 supplied
conn.execute("SELECT * FROM products WHERE category = ?", ("monitory"))
# ✅
conn.execute("SELECT * FROM products WHERE category = ?", ("monitory",))
```

**Wartość wklejona f-stringiem** — apostrof w danych psuje zapytanie (a złośliwy użytkownik
może dopisać własny SQL — o tym lekcja 05):

```python
name = "Kabel O'Neill"
# ❌ OperationalError: near "Neill": syntax error
conn.execute(f"SELECT * FROM products WHERE name = '{name}'")
# ✅ apostrof to zwykły znak
conn.execute("SELECT * FROM products WHERE name = ?", (name,))
```

**`OR` bez nawiasów** — `AND` wiąże mocniej, więc warunek łapie więcej wierszy, niż chcesz:

```sql
-- ❌ także monitory za 1199 zł
WHERE category = 'monitory' OR category = 'audio' AND price < 500
-- ✅
WHERE (category = 'monitory' OR category = 'audio') AND price < 500
```

**Cudzysłów zamiast apostrofów** — w SQL `"..."` to nazwa kolumny, a nie napis. Tutaj
`"category"` to kolumna `category`, więc warunek porównuje kolumnę samą ze sobą i przepuszcza
wszystkie 7 wierszy:

```sql
-- ❌ wszystkie produkty
SELECT name FROM products WHERE category = "category"
-- ✅ [] — nie ma takiej kategorii
SELECT name FROM products WHERE category = 'category'
```

## Zadanie

Funkcje dostają połączenie `conn` z gotową tabelą `books`:

```sql
CREATE TABLE books (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    year INTEGER NOT NULL,   -- rok wydania
    price REAL NOT NULL,     -- cena w zł
    -- średnia ocen; NULL = książka nie ma jeszcze ocen
    rating REAL
)
```

Wartości przekazuj przez placeholdery `?`. Każdy wynik ma ustaloną kolejność — bez `ORDER BY`
testy nie przejdą.

1. **`titles_by_author(conn, author)`** — lista tytułów (napisów) książek autora o **dokładnie**
   takim imieniu i nazwisku, od najstarszej (`year`); przy tym samym roku — alfabetycznie po tytule.
   Przykład: `titles_by_author(conn, "Stanisław Lem")` → `["Powrót z gwiazd", "Solaris", "Bajki robotów", "Cyberiada"]`.
   Autor bez książek (także `"stanisław lem"` — inna wielkość liter) → `[]`. Nazwisko z apostrofem
   (`"Flann O'Brien"`) ma działać, a próba w stylu `"x' OR '1'='1"` ma zwrócić `[]`.
   `author` niebędący napisem → `TypeError`.
2. **`books_within_budget(conn, budget)`** — lista krotek `(tytuł, cena)` książek w cenie
   **do `budget` włącznie**, od najtańszej; przy tej samej cenie — alfabetycznie po tytule.
   Przykład: `books_within_budget(conn, 27)` → `[("Bajki robotów", 24.5), ("Quo vadis", 27.0)]`.
   `budget` niebędący liczbą (`int` albo `float`; `bool` się nie liczy) → `TypeError`,
   ujemny → `ValueError`.
3. **`top_rated(conn, n)`** — lista krotek `(tytuł, ocena)` `n` najlepiej ocenianych książek,
   od najwyższej oceny; przy tej samej ocenie — alfabetycznie po tytule. Książki bez oceny (`NULL`)
   nigdy nie trafiają do wyniku, nawet gdy `n` jest większe niż liczba ocenionych książek.
   Przykład: `top_rated(conn, 1)` → `[("Solaris", 4.7)]`, `top_rated(conn, 0)` → `[]`.
   `n` niebędące `int` (także `bool`) → `TypeError`, ujemne `n` → `ValueError`.
4. **`search_titles(conn, phrase)`** — alfabetyczna lista tytułów **zawierających** `phrase`
   w dowolnym miejscu; wielkość liter A–Z nie ma znaczenia. Przykład: `search_titles(conn, "OL")`
   → `["Solaris", "Trzeci policjant"]`. Pusta fraza pasuje do wszystkich tytułów, brak dopasowań → `[]`.
   `phrase` niebędące napisem → `TypeError`.

Dla pustej tabeli każda funkcja zwraca `[]`.
