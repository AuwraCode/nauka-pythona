# sqlite3 w Pythonie i SQL injection

Do tej pory wystarczało `conn.execute(...).fetchall()`. W tej lekcji poznasz moduł `sqlite3`
dokładniej — połączenie, kursor, parametry, wiersze jako słowniki — i najważniejszy temat
bezpieczeństwa w pracy z bazą: **SQL injection**.

## Połączenie

```python
import sqlite3
from contextlib import closing

# baza w pliku app.db; jeśli go nie ma, zostanie utworzony
file_db = sqlite3.connect("app.db")
# połączenie trzeba zamknąć samodzielnie
file_db.close()
# baza w pamięci — znika po zamknięciu połączenia
memory_db = sqlite3.connect(":memory:")
memory_db.close()

# closing() zamknie połączenie po bloku
with closing(sqlite3.connect(":memory:")) as db:
    db.execute("SELECT 1 + 1").fetchone()   # (2,)
db.execute("SELECT 1")
# ProgrammingError: Cannot operate on a closed database.
```

Uwaga: samo `with conn:` (bez `closing`) **nie zamyka** połączenia — zatwierdza albo cofa
transakcję. O tym w lekcji 06. Funkcje z zadań dostają gotowe połączenie od wywołującego,
więc go nie zamykają — to zadanie tego, kto je otworzył.

W przykładach poniżej używamy tabeli notatek:

```python
conn = sqlite3.connect(":memory:")
conn.executescript("""
    CREATE TABLE notes (
        id INTEGER PRIMARY KEY,
        owner TEXT NOT NULL,
        title TEXT NOT NULL,
        archived INTEGER NOT NULL DEFAULT 0
    );
    INSERT INTO notes (owner, title, archived) VALUES
        ('ala', 'Lista zakupów', 0),
        ('ala', 'Stare hasło do Wi-Fi', 1),
        ('bartek', 'PIN do karty', 0),
        ('celina', 'Pomysł na prezent', 0);
""")
```

## Kursor

Zapytania wykonuje **kursor**. Pamięta wynik ostatniego zapytania i oddaje go po kawałku —
każdy wiersz tylko raz:

```python
cursor = conn.cursor()
cursor.execute("SELECT id, owner, title FROM notes ORDER BY id")
cursor.fetchone()
# (1, 'ala', 'Lista zakupów')
cursor.fetchmany(2)
# [(2, 'ala', 'Stare hasło do Wi-Fi'), (3, 'bartek', 'PIN do karty')]
cursor.fetchall()
# [(4, 'celina', 'Pomysł na prezent')] — to, co zostało
cursor.fetchone()
# None — wiersze się skończyły
```

`conn.execute(...)` to skrót: tworzy kursor, wykonuje zapytanie i zwraca ten kursor. Po kursorze
można też iterować pętlą — przy dużych wynikach to oszczędza pamięć, bo wiersze nie trafiają
naraz do listy:

```python
for owner, title in conn.execute(
    "SELECT owner, title FROM notes WHERE archived = ? ORDER BY id",
    (0,)
):
    print(owner, "->", title)
    # ala -> Lista zakupów, bartek -> PIN do karty,
    # celina -> Pomysł na prezent
```

Nazwy kolumn wyniku są w `cursor.description` (pierwszy element każdej krotki):

```python
cursor = conn.execute("SELECT id, title AS name FROM notes")
[column[0] for column in cursor.description]   # ['id', 'name']
```

## Parametry

Placeholdery są dwóch rodzajów:

```python
# kolejno, krotka
conn.execute(
    "SELECT title FROM notes WHERE owner = ? AND archived = ?",
    ("ala", 0)
)
# po nazwie, słownik
conn.execute(
    "SELECT title FROM notes WHERE owner = :owner "
    "AND archived = :archived",
    {"owner": "ala", "archived": 0},
).fetchall()
# [('Lista zakupów',)]
```

Nazwane placeholdery przydają się, gdy wartość występuje w zapytaniu kilka razy albo dane i tak
są słownikiem. Wymagają słownika — krotka kończy się `ProgrammingError`.

`executemany` wykonuje to samo polecenie dla każdego elementu listy, a `rowcount` podaje
łączną liczbę zmienionych wierszy:

```python
cursor = conn.executemany(
    "INSERT INTO notes (owner, title) VALUES (:owner, :title)",
    [
        {"owner": "dawid", "title": "Plan treningu"},
        {"owner": "dawid", "title": "Książki do przeczytania"}
    ],
)
cursor.rowcount   # 2
conn.commit()
```

## Typy

| SQLite | Python |
|---|---|
| `INTEGER` | `int` |
| `REAL` | `float` |
| `TEXT` | `str` |
| `BLOB` | `bytes` |
| `NULL` | `None` |

```python
conn.execute("SELECT 42, 3.14, 'tekst', x'CAFE', NULL, TRUE").fetchone()
# (42, 3.14, 'tekst', b'\xca\xfe', None, 1)
```

SQLite nie ma osobnego typu logicznego — `TRUE` to po prostu `1`. Jeśli funkcja ma zwracać
`bool`, zamień wartość funkcją `bool()`: `bool(1)` → `True`.

## Wiersze jako słowniki: row_factory

Krotki są wygodne przy rozpakowywaniu, ale przy wielu kolumnach łatwo pomylić indeksy.
`row_factory` decyduje, w jakiej postaci kursor oddaje wiersze. Wbudowane `sqlite3.Row` pozwala
sięgać do kolumn po nazwie:

```python
cursor = conn.cursor()
cursor.row_factory = sqlite3.Row            # tylko ten kursor
row = cursor.execute(
    "SELECT id, owner, title FROM notes WHERE id = ?", (3,)
).fetchone()
row["title"]    # 'PIN do karty'
row[0]          # 3 — indeksy też działają
row.keys()      # ['id', 'owner', 'title']
dict(row)       # {'id': 3, 'owner': 'bartek', 'title': 'PIN do karty'}
conn.row_factory   # None — ustawienie połączenia się nie zmieniło
```

`row_factory` można ustawić także na całym połączeniu (`conn.row_factory = sqlite3.Row`), ale wtedy
zmieniasz je dla **każdego**, kto korzysta z tego połączenia — także dla kodu, który oczekuje
krotek. Funkcja, która dostaje cudze połączenie, powinna ustawić `row_factory` na własnym kursorze.

`row_factory` może też być Twoją funkcją — dostaje kursor i krotkę z wartościami:

```python
def dict_factory(cursor, row):
    return {
        column[0]: value
        for column, value in zip(cursor.description, row)
    }

cursor = conn.cursor()
cursor.row_factory = dict_factory
cursor.execute(
    "SELECT id, title FROM notes WHERE owner = ? ORDER BY id", ("ala",)
).fetchall()
# [{'id': 1, 'title': 'Lista zakupów'},
#  {'id': 2, 'title': 'Stare hasło do Wi-Fi'}]
```

## SQL injection — krok po kroku

Weź funkcję, która pokazuje aktywne notatki użytkownika i wkleja jego nazwę f-stringiem:

```python
def active_notes_unsafe(conn, owner):
    sql = (f"SELECT title FROM notes WHERE owner = '{owner}' "
           "AND archived = 0")
    return conn.execute(sql).fetchall()
```

Dla zwykłej nazwy działa. Ale `owner` pochodzi od użytkownika — a ten może wpisać cokolwiek
(w tabeli jest teraz 6 notatek, z dwiema Dawida):

| wpisane `owner` | SQL po wklejeniu | wynik |
|---|---|---|
| `ala` | `... WHERE owner = 'ala' AND archived = 0` | `[('Lista zakupów',)]` |
| `x' OR '1'='1` | `... WHERE owner = 'x' OR '1'='1' AND archived = 0` | 5 aktywnych notatek **wszystkich** użytkowników |
| `ala' --` | `... WHERE owner = 'ala' --' AND archived = 0` | także zarchiwizowane „Stare hasło do Wi-Fi” |
| `x' UNION SELECT sql FROM sqlite_master --` | `... WHERE owner = 'x' UNION SELECT sql FROM sqlite_master --' ...` | definicja tabeli `notes` |

Co się dzieje:

1. Apostrof z danych **zamyka napis** w zapytaniu. Wszystko, co jest za nim, baza czyta jako SQL.
2. `OR '1'='1'` dokleja warunek zawsze prawdziwy. Ponieważ `AND` wiąże mocniej, warunek
   to `owner = 'x' OR ('1'='1' AND archived = 0)` — każda aktywna notatka.
3. `--` zaczyna komentarz, więc reszta zapytania (`AND archived = 0`) przestaje działać.
4. `UNION SELECT` dokleja wynik **dowolnego innego zapytania** — z każdej tabeli w bazie.
   `sqlite_master` to wbudowany spis tabel, więc atakujący poznaje cały schemat.

Próba dopisania drugiego polecenia (`x'; DROP TABLE notes; --`) kończy się błędem
`ProgrammingError: You can only execute one statement at a time.` — `execute` przyjmuje jedno
polecenie naraz. To jednak żadna ochrona: trzy ataki z tabeli to pojedyncze zapytania.

### Jak chronią parametry

```python
def active_notes(conn, owner):
    return conn.execute(
        "SELECT title FROM notes WHERE owner = ? AND archived = 0",
        (owner,)
    ).fetchall()

active_notes(conn, "ala")
# [('Lista zakupów',)]
active_notes(conn, "x' OR '1'='1")
# [] — nie ma użytkownika o takiej (dziwnej) nazwie
active_notes(conn, "ala' --")
# []
```

Z placeholderem baza najpierw **kompiluje** zapytanie (z dziurą w miejscu `?`), a wartość dostaje
dopiero potem, jako dane. Cokolwiek w niej jest — apostrofy, `--`, `UNION` — nigdy nie staje się
częścią SQL. To jedyna pewna ochrona; ręczne „czyszczenie” napisów zawsze coś przeoczy.

## Nazwy kolumn nie mogą być parametrem

Placeholder zastępuje tylko **wartość**. Nazwy tabeli, kolumny czy słowa `DESC` nie da się nim
przekazać:

```python
conn.execute(
    "SELECT title FROM notes WHERE owner = ? ORDER BY ?",
    ("dawid", "title")
).fetchall()
# [('Plan treningu',), ('Książki do przeczytania',)] — nieposortowane!
```

`ORDER BY ?` sortuje po stałym napisie `'title'` (takim samym dla każdego wiersza), więc nie sortuje
wcale. Gdy użytkownik wybiera sortowanie, sprawdź jego wybór na **zamkniętej liście** i do zapytania
wstaw fragment SQL zapisany w Twoim własnym kodzie:

```python
# klucz od użytkownika -> Twój SQL
SORT_COLUMNS = {"tytuł": "title", "najnowsze": "id DESC"}

def notes_sorted(conn, owner, sort):
    if sort not in SORT_COLUMNS:
        raise ValueError(f"nieznane sortowanie: {sort!r}")
    order = SORT_COLUMNS[sort]
    return conn.execute(
        f"SELECT title FROM notes WHERE owner = ? ORDER BY {order}",
        (owner,)
    ).fetchall()

notes_sorted(conn, "ala", "najnowsze")
# [('Stare hasło do Wi-Fi',), ('Lista zakupów',)]
notes_sorted(conn, "ala", "title; DROP TABLE notes")
# ValueError: nieznane sortowanie: ...
```

f-string jest tu bezpieczny, bo wkleja tylko napis z Twojego słownika — nigdy tekst od użytkownika.
Wartość (`owner`) nadal idzie przez `?`.

## LIKE i znaki specjalne

Parametr chroni przed SQL injection, ale w `LIKE` znaki `%` i `_` z danych nadal są **wzorcem**.
Po dodaniu notatek `'Rabat 50% na buty'` i `'plan_tygodnia'` wyszukiwanie frazy `%` zwraca
wszystkie 8 notatek, a frazy `_` — także wszystkie (podkreślnik pasuje do każdego znaku).
Żeby szukać dosłownie, poprzedź znaki specjalne **znakiem ucieczki** i podaj go w `ESCAPE`:

```python
def escape_like(text):
    # najpierw ukośnik, potem % i _ — inaczej ukośniki dodane
    # w kolejnych krokach zostałyby zdublowane
    return (
        text.replace("\\", "\\\\")
        .replace("%", "\\%")
        .replace("_", "\\_")
    )

escape_like("50%_off")   # '50\\%\\_off', czyli 50\%\_off

def search(conn, phrase):
    pattern = f"%{escape_like(phrase)}%"
    return conn.execute(
        r"SELECT title FROM notes WHERE title LIKE ? ESCAPE '\'",
        (pattern,)
    ).fetchall()

search(conn, "%")     # [('Rabat 50% na buty',)]
search(conn, "_")     # [('plan_tygodnia',)]
```

Zapytanie z ukośnikiem zapisz jako surowy napis `r"..."` — w zwykłym napisie Pythona `\'` to
apostrof, więc do bazy trafiłoby `ESCAPE ''`.

## Typowe błędy

**Wartość wklejona f-stringiem** — otwiera drogę do SQL injection, a zwykły apostrof (`O'Brien`)
psuje zapytanie:

```python
conn.execute(f"SELECT * FROM notes WHERE owner = '{owner}'")     # ❌
conn.execute("SELECT * FROM notes WHERE owner = ?", (owner,))    # ✅
```

**Placeholder w apostrofach** — `'?'` to zwykły napis ze znakiem zapytania, a nie miejsce na wartość:

```python
# ❌ ProgrammingError: ... uses 0, and there are 1 supplied.
conn.execute("SELECT title FROM notes WHERE owner = '?'", ("ala",))
# ✅
conn.execute("SELECT title FROM notes WHERE owner = ?", ("ala",))
```

**Nazwa kolumny przez placeholder** — `ORDER BY ?` nie zgłasza błędu, tylko nie sortuje:

```python
# ❌ kolejność przypadkowa
conn.execute("SELECT title FROM notes ORDER BY ?", (column,))
# ✅ po sprawdzeniu na liście
conn.execute(f"SELECT title FROM notes ORDER BY {SORT_COLUMNS[choice]}")
```

**Nazwane placeholdery z krotką** — `:owner` wymaga słownika:

```python
# ❌ ProgrammingError: Binding 1 (':owner') is a named parameter...
conn.execute(
    "SELECT title FROM notes WHERE owner = :owner", ("ala",)
)

# ✅
conn.execute(
    "SELECT title FROM notes WHERE owner = :owner", {"owner": "ala"}
)
```

**`row_factory` ustawione na cudzym połączeniu** — od tej chwili każde zapytanie wywołującego
zwraca `Row` zamiast krotek:

```python
# ❌ zmienia połączenie dla wszystkich
conn.row_factory = sqlite3.Row
# ✅ zmienia tylko Twój kursor
cursor = conn.cursor(); cursor.row_factory = sqlite3.Row
```

## Zadanie

Funkcje dostają połączenie `conn` z tabelą użytkowników:

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL,
    city TEXT,                              -- NULL = nie podano
    is_admin INTEGER NOT NULL DEFAULT 0     -- 0 albo 1
)
```

Wartości od użytkownika zawsze przekazuj przez placeholdery. Testy próbują SQL injection
(np. `"' OR '1'='1"`, `"admin' --"`, `"Robert'); DROP TABLE users;--"`) — żadna taka próba nie może
zwrócić cudzych danych ani niczego zmienić w tabeli. Nie zmieniaj `conn.row_factory`.

1. **`find_user(conn, username)`** — użytkownik o **dokładnie** takiej nazwie jako słownik
   z kluczami `"id"`, `"username"`, `"email"`, `"city"` i `"is_admin"`, przy czym `"is_admin"`
   ma być typu `bool`. Przykład: `find_user(conn, "anna")` →
   `{"id": 4, "username": "anna", "email": "anna@firma.pl", "city": None, "is_admin": False}`.
   Brak użytkownika → `None`. `username` niebędące napisem → `TypeError`.
2. **`add_users(conn, users)`** — dodaje użytkowników z listy słowników (użyj `executemany`).
   Każdy słownik ma klucze `"username"` i `"email"` oraz opcjonalnie `"city"` (brak → `NULL`);
   `is_admin` zostaje domyślne. Zwraca liczbę dodanych użytkowników (pusta lista → `0`).
   Wartości zapisz dokładnie tak, jak przyszły — także z apostrofami. **Najpierw** sprawdź całą
   listę, potem zapisuj: `users` niebędące listą (albo krotką) albo element niebędący słownikiem →
   `TypeError`; brak klucza `"username"` albo `"email"` w którymkolwiek słowniku → `ValueError`,
   i wtedy do tabeli nie trafia nic. Na końcu `conn.commit()`.
3. **`search_users(conn, phrase, order_by="username")`** — lista nazw użytkowników (napisów),
   których `username` **albo** `email` zawiera `phrase`; wielkość liter A–Z nie ma znaczenia.
   Znaki `%`, `_` i `\` w `phrase` to zwykłe znaki: `search_users(conn, "_")` zwraca tylko
   użytkowników z podkreślnikiem w nazwie albo e-mailu. Pusta fraza pasuje do wszystkich.
   Wynik sortuj rosnąco po kolumnie `order_by`, a przy remisie po `id`. `order_by` musi być
   dokładnie jednym z napisów `"username"`, `"email"`, `"id"` — każda inna wartość (np. `"id DESC"`,
   `"USERNAME"`, `None`) → `ValueError`. `phrase` niebędące napisem → `TypeError`.
