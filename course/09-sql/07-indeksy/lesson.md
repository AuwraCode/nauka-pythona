# Indeksy i EXPLAIN QUERY PLAN

Bez indeksu baza szuka wierszy tak, jak Ty szukasz słowa w książce bez skorowidza: przegląda
**każdą** stronę. To **pełny skan tabeli**. **Indeks** to dodatkowa, posortowana struktura
(drzewo B-tree) z wartościami wybranej kolumny i wskaźnikami do wierszy. W posortowanym zbiorze
200 000 wartości właściwą znajdziesz w około 18 krokach (log₂ 200 000 ≈ 17,6), a nie w 200 000.

Przykłady w tej lekcji korzystają z dużej tabeli zdarzeń:

```python
import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("""
    CREATE TABLE events (
        id INTEGER PRIMARY KEY,
        user_id INTEGER NOT NULL,
        kind TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
""")
KINDS = ["login", "logout", "purchase", "search"]
conn.executemany(
    "INSERT INTO events (user_id, kind, created_at) VALUES (?, ?, ?)",
    (
        (i % 5000, KINDS[i % 4],
         f"2024-{i % 12 + 1:02d}-{i % 28 + 1:02d} {i % 24:02d}:00:00")
        for i in range(200_000)
    ),
)
conn.commit()
```

## EXPLAIN QUERY PLAN

Dopisane przed zapytaniem `EXPLAIN QUERY PLAN` sprawia, że baza **nie wykonuje** zapytania,
tylko opisuje, jak zamierza je wykonać:

```python
conn.execute(
    "EXPLAIN QUERY PLAN SELECT * FROM events WHERE user_id = ?", (42,)
).fetchall()
# [(2, 0, 216, 'SCAN events')]
```

Każdy wiersz planu to krotka `(id, parent, notused, detail)`. Pierwsze trzy liczby to wewnętrzna
numeracja (mogą się różnić między wersjami SQLite) — liczy się czwarta kolumna, opis. Dalej
korzystamy z pomocniczej funkcji:

```python
def plan(sql, params=()):
    return [
        row[3]
        for row in conn.execute("EXPLAIN QUERY PLAN " + sql, params)
    ]
```

Doklejamy tu tekst zapytania do `EXPLAIN QUERY PLAN` zwykłym `+` — to bezpieczne, bo `sql` pochodzi
z naszego kodu, a wartości nadal idą osobno, przez parametry.

`SCAN events` znaczy: przejrzyj całą tabelę wiersz po wierszu. Dla 200 000 wierszy, z których
pasuje 40.

## CREATE INDEX

```python
conn.execute("CREATE INDEX idx_events_user ON events (user_id)")
plan("SELECT * FROM events WHERE user_id = ?", (42,))
# ['SEARCH events USING INDEX idx_events_user (user_id=?)']
```

Teraz baza **szuka** (`SEARCH`) w indeksie `idx_events_user`, a w nawiasie widać, który warunek
obsłużył indeks. Na przykładowym laptopie to zapytanie trwało ok. 2 ms bez indeksu i ok.
0,014 ms z indeksem — ponad sto razy szybciej. Im większa tabela, tym większa różnica.

Indeksom nadaje się nazwy w stylu `idx_<tabela>_<kolumny>`. Ponowne `CREATE INDEX` z tą samą nazwą
kończy się błędem `index ... already exists`, więc w skryptach, które mogą się uruchomić kilka razy,
pisze się `CREATE INDEX IF NOT EXISTS ...`. Indeks usuwa `DROP INDEX nazwa`.

## Jak czytać plan

| fragment planu | znaczenie |
|---|---|
| `SCAN events` | przegląda całą tabelę |
| `SEARCH events USING INDEX idx (user_id=?)` | znajduje wiersze przez indeks; w nawiasie — warunki, które obsłużył indeks |
| `USING COVERING INDEX idx` | indeks zawiera wszystkie potrzebne kolumny — tabela w ogóle nie jest czytana |
| `USING INTEGER PRIMARY KEY (rowid=?)` | wyszukiwanie po kluczu głównym — on działa jak indeks zawsze |
| `USE TEMP B-TREE FOR ORDER BY` | osobne sortowanie, bo żaden indeks nie daje gotowej kolejności |
| `USING AUTOMATIC COVERING INDEX (kolumna=?)` | indeks tymczasowy, który SQLite zbudował na czas jednego zapytania (nie ma nazwy) |
| `MULTI-INDEX OR`, `INDEX 1`, `INDEX 2` | warunek z `OR` obsłużony kilkoma indeksami — każdy w osobnym wierszu `SEARCH` |

```python
plan("SELECT user_id, id FROM events WHERE user_id = ?", (42,))
# ['SEARCH events USING COVERING INDEX idx_events_user (user_id=?)']
# — id (rowid) też jest w indeksie
plan("SELECT * FROM events WHERE id = ?", (42,))
# ['SEARCH events USING INTEGER PRIMARY KEY (rowid=?)']
plan("SELECT * FROM events ORDER BY created_at")
# ['SCAN events', 'USE TEMP B-TREE FOR ORDER BY']
```

## Indeks na kilku kolumnach — krok po kroku

Indeks może obejmować kilka kolumn. Wtedy wpisy są posortowane po pierwszej kolumnie, a przy
równej pierwszej — po drugiej (jak książka telefoniczna: nazwisko, potem imię):

```python
conn.execute(
    "CREATE INDEX idx_events_kind_created ON events (kind, created_at)"
)
```

Tak wygląda początek tego indeksu:

| kind | created_at | rowid |
|---|---|---|
| login | 2024-01-01 00:00:00 | 1 |
| login | 2024-01-01 00:00:00 | 169 |
| login | 2024-01-01 00:00:00 | 337 |
| … | … | … |
| logout | 2024-02-02 01:00:00 | 2 |
| … | … | … |

Wszystkie `login` leżą obok siebie i są posortowane po dacie. Dlatego indeks pomaga tylko wtedy,
gdy warunek dotyczy **początku** listy kolumn:

| warunek | plan |
|---|---|
| `kind = ?` | `SEARCH ... (kind=?)` — skok do bloku `login` |
| `kind = ? AND created_at >= ? AND created_at < ?` | `SEARCH ... (kind=? AND created_at>? AND created_at<?)` — skok do bloku i zakres dat w nim |
| `created_at >= ? AND created_at < ?` | `SCAN events` — marcowe daty są rozrzucone po blokach wszystkich rodzajów |
| `kind = ? ORDER BY created_at` | `SEARCH ... (kind=?)` bez `TEMP B-TREE` — wiersze wychodzą z indeksu już posortowane |

Zasada: najpierw kolumny porównywane przez `=`, na końcu kolumna z zakresem (`<`, `>=`, `BETWEEN`)
albo sortowaniem.

## Kiedy indeks nie pomaga

Indeks zawiera wartości kolumny. Jeśli warunek dotyczy **wyniku funkcji** na kolumnie, baza
musi policzyć tę funkcję dla każdego wiersza — indeks jest bezużyteczny:

```python
plan("SELECT * FROM events WHERE upper(kind) = ?", ("LOGIN",))
# ['SCAN events']
plan("SELECT * FROM events "
     "WHERE kind = ? AND strftime('%m', created_at) = ?",
     ("login", "03"))
# ['SEARCH events USING INDEX idx_events_kind_created (kind=?)']
# — indeks tylko dla kind
```

W drugim zapytaniu indeks zawęża wiersze do jednego rodzaju (50 000 wierszy), ale datę baza
sprawdza już w każdym z nich. Ten sam warunek zapisany jako **zakres na samej kolumnie** pozwala
indeksowi zawęzić także daty. Daty w formacie `'RRRR-MM-DD GG:MM:SS'` porównują się jak napisy,
więc „5 marca” to wszystko od `'2024-03-05'` (włącznie) do `'2024-03-06'` (wyłącznie):

```python
plan("SELECT * FROM events "
     "WHERE kind = ? AND created_at >= ? AND created_at < ?",
     ("login", "2024-03-05", "2024-03-06"))
# ['SEARCH events USING INDEX idx_events_kind_created
#   (kind=? AND created_at>? AND created_at<?)']
```

W planie SQLite pisze `>` także dla `>=`. Podobnie z `LIKE`: w SQLite nie rozróżnia ono wielkości
liter, a zwykły indeks tak — dlatego `kind LIKE 'log%'` daje `SCAN events`.

## Indeksy kosztują

Indeks trzeba aktualizować przy każdym `INSERT`, `UPDATE` i `DELETE`. Wstawienie tych samych
200 000 wierszy do tabeli z trzema indeksami trwało na przykładowym laptopie mniej więcej trzy
razy dłużej (ok. 0,32 s zamiast 0,11 s), a każdy indeks zajmuje też miejsce. Twórz więc indeksy
dla kolumn, po których naprawdę szukasz, łączysz tabele (`JOIN ... ON`) albo sortujesz — nie dla
każdej kolumny. Małej tabeli (kilkaset wierszy) indeks prawie nie przyspieszy.

- **Klucz główny** (`INTEGER PRIMARY KEY`) jest indeksem zawsze.
- **`UNIQUE`** w definicji tabeli tworzy automatycznie indeks o nazwie w stylu `sqlite_autoindex_accounts_1`.
  Indeks unikalny możesz też dodać później: `CREATE UNIQUE INDEX idx_x ON accounts (email)` — działa
  wtedy jak ograniczenie `UNIQUE` (duplikat → `IntegrityError`).
- **Klucz obcy** w SQLite nie dostaje indeksu sam. Kolumnę taką jak `orders.customer_id`, używaną
  w `JOIN`, zwykle warto zaindeksować.

Spis indeksów jest w tabeli systemowej `sqlite_master`, a szczegóły pokażą polecenia `PRAGMA`:

```python
conn.execute(
    "SELECT name, tbl_name FROM sqlite_master "
    "WHERE type = 'index' ORDER BY name"
).fetchall()
# [('idx_events_kind_created', 'events'), ('idx_events_user', 'events')]
conn.execute("PRAGMA index_info(idx_events_kind_created)").fetchall()
# [(0, 2, 'kind'), (1, 3, 'created_at')]
# — (pozycja w indeksie, numer kolumny w tabeli, nazwa)
```

## Typowe błędy

**Kolumna z zakresem przed kolumną z równością** — indeks `(created_at, kind)` obsłuży zakres dat,
ale `kind` sprawdzi już wiersz po wierszu:

```sql
-- ❌ plan: (created_at>? AND created_at<?)
CREATE INDEX idx_events_created_kind ON events (created_at, kind)
-- ✅ plan: (kind=? AND created_at>? AND created_at<?)
CREATE INDEX idx_events_kind_created ON events (kind, created_at)
```

**Funkcja na zaindeksowanej kolumnie** — `upper()`, `lower()`, `substr()` i spółka wyłączają indeks:

```sql
-- ❌ SCAN events
SELECT * FROM events WHERE upper(kind) = 'LOGIN'
-- ✅ dane zapisuj od razu w jednej postaci
SELECT * FROM events WHERE kind = 'login'
```

**Funkcja daty zamiast zakresu** — `date(created_at) = '2024-03-05'` daje ten sam wynik co zakres,
ale indeks nie zawęzi dat:

```sql
-- ❌ indeks tylko dla kind
WHERE kind = ?
    AND date(created_at) = '2024-03-05'

-- ✅ indeks dla obu
WHERE kind = ?
    AND created_at >= '2024-03-05' AND created_at < '2024-03-06'
```

**Indeks tworzony przy każdym uruchomieniu bez `IF NOT EXISTS`** — drugi raz kończy się błędem:

```python
# ❌ OperationalError: index idx_events_user already exists
conn.execute(
    "CREATE INDEX idx_events_user ON events (user_id)"
)

# ✅
conn.execute(
    "CREATE INDEX IF NOT EXISTS idx_events_user ON events (user_id)"
)
```

**Indeksy „na zapas”** — każdy zwalnia zapisy, a indeks `(kind, created_at)` obsłuży też samo
`kind = ?` (to początek jego listy kolumn), więc osobny indeks na `kind` nic nie daje:

```sql
-- ❌ zbędny obok (kind, created_at)
CREATE INDEX idx_events_kind ON events (kind);
-- ❌ „na wszelki wypadek”
CREATE INDEX idx_events_created ON events (created_at);
-- ✅ pod zapytanie, które naprawdę wykonujesz
CREATE INDEX idx_events_kind_created ON events (kind, created_at);
```

Zamiast zgadywać, sprawdź `EXPLAIN QUERY PLAN` dla zapytań, które aplikacja faktycznie wysyła.

## Zadanie

Funkcje dostają połączenie `conn` z bazą sklepu (na starcie bez żadnych indeksów; zamówień jest
ponad 600):

```sql
CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    email TEXT NOT NULL,
    city TEXT NOT NULL
);
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    -- 'new', 'paid', 'shipped' albo 'cancelled'
    status TEXT NOT NULL,
    created_at TEXT NOT NULL,      -- 'RRRR-MM-DD GG:MM:SS'
    total INTEGER NOT NULL         -- w groszach
);
```

1. **`query_plan(conn, sql, params=())`** — lista opisów (napisów) z planu zapytania `sql`
   z parametrami `params`, w kolejności wierszy planu — czyli czwarta kolumna wyniku
   `EXPLAIN QUERY PLAN`. Samo zapytanie **nie może się wykonać** (testy sprawdzą to na `DELETE`).
   `sql` niebędące napisem → `TypeError`.
2. **`used_indexes(conn, sql, params=())`** — posortowana lista **nazw** indeksów, z których korzysta
   plan zapytania, bez powtórzeń. Liczą się opisy z `USING INDEX nazwa` i `USING COVERING INDEX nazwa`;
   klucz główny (`USING INTEGER PRIMARY KEY`) i indeksy tymczasowe (`USING AUTOMATIC ... INDEX`,
   bez nazwy) się nie liczą, a wiersze `INDEX 1`, `INDEX 2` z planu dla `OR` to nie nazwy indeksów.
   Przykład: plan `['SCAN c', 'SEARCH o USING INDEX idx_orders_customer (customer_id=?)']` →
   `["idx_orders_customer"]`; plan bez indeksów → `[]`. `sql` niebędące napisem → `TypeError`.
3. **`create_indexes(conn)`** — tworzy trzy indeksy:
   `idx_orders_customer` na `orders (customer_id)`, `idx_orders_status_created` na
   `orders (status, created_at)` (w tej kolejności kolumn) oraz **unikalny** `idx_customers_email`
   na `customers (email)`. Drugie wywołanie nie może zgłosić błędu.
4. **`orders_in_month(conn, status, year, month)`** — lista krotek `(id, created_at, total)`
   zamówień o statusie `status` złożonych w danym miesiącu (od pierwszej sekundy pierwszego dnia
   do ostatniej sekundy ostatniego dnia), od najstarszego; przy tej samej chwili — rosnąco po `id`.
   Przykład: dla grudnia 2023 liczą się zamówienia od `'2023-12-01 00:00:00'` do `'2023-12-31 23:59:59'`.
   Zapytanie musi korzystać z indeksu `idx_orders_status_created` **także dla dat** — testy
   podglądają wykonany `SELECT` i sprawdzają jego plan (ma zawierać
   `idx_orders_status_created (status=? AND created_at...`). `status` niebędący napisem albo
   `year` / `month` niebędące `int` (także `bool`) → `TypeError`; `month` spoza 1–12 → `ValueError`.
   W testach tej funkcji indeksy już istnieją — tworzą je same testy.
