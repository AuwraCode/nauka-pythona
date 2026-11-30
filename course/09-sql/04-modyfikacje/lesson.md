# INSERT, UPDATE, DELETE i ograniczenia

Do tej pory dane tylko czytaliśmy. Teraz czas je zmieniać: `INSERT` dodaje wiersze, `UPDATE`
je zmienia, a `DELETE` usuwa. Żeby w tabeli nie wylądowały bzdury (produkt bez nazwy, ujemna
cena, dwa konta na jeden e-mail), w definicji tabeli zapisuje się **ograniczenia** — baza sama
pilnuje, żeby żaden wiersz ich nie łamał.

## CREATE TABLE i ograniczenia

```python
import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("PRAGMA foreign_keys = ON")   # o tym za chwilę
conn.executescript("""
    CREATE TABLE categories (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL UNIQUE
    );
    CREATE TABLE products (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        price REAL NOT NULL CHECK (price > 0),
        stock INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
        category_id INTEGER NOT NULL REFERENCES categories(id)
    );
""")
```

Każda kolumna ma nazwę, typ (`INTEGER`, `REAL`, `TEXT`, `BLOB`) i opcjonalnie ograniczenia:

| ograniczenie | znaczenie |
|---|---|
| `INTEGER PRIMARY KEY` | klucz główny; gdy go nie podasz, SQLite sam nada kolejny numer |
| `NOT NULL` | wartość jest obowiązkowa |
| `UNIQUE` | wartość nie może się powtórzyć w tabeli |
| `UNIQUE (a, b)` | jako osobna linia: nie może się powtórzyć **para** wartości `(a, b)` |
| `DEFAULT 0` | wartość wstawiana, gdy w `INSERT` pominiesz kolumnę |
| `CHECK (warunek)` | każdy wiersz musi spełniać warunek |
| `REFERENCES categories(id)` | klucz obcy: taka wartość musi istnieć w `categories.id` |

### Klucze obce trzeba włączyć

W SQLite sprawdzanie kluczy obcych jest **domyślnie wyłączone** — trzeba je włączyć osobno
w każdym połączeniu, zanim zaczniesz zmieniać dane:

```python
other = sqlite3.connect(":memory:")             # nowe połączenie
other.execute("PRAGMA foreign_keys").fetchone()  # (0,) — wyłączone
# ... tu te same CREATE TABLE co wyżej ...
other.execute(
    "INSERT INTO products (name, price, category_id) "
    "VALUES ('Sierota', 10.0, 99)"
)
other.execute("SELECT * FROM products").fetchall()
# [(1, 'Sierota', 10.0, 0, 99)] — przeszło bez błędu!
```

Kategorii 99 nie ma, a wiersz i tak trafił do tabeli. Po `PRAGMA foreign_keys = ON` ten sam
`INSERT` kończy się błędem. Wewnątrz otwartej transakcji (lekcja 06) ta instrukcja nic nie robi,
dlatego wykonuje się ją zaraz po połączeniu.

## INSERT — dodawanie wierszy

```python
cursor = conn.execute(
    "INSERT INTO categories (name) VALUES (?)", ("książki",)
)
cursor.lastrowid   # 1 — id nadane przez bazę
cursor = conn.execute(
    "INSERT INTO categories (name) VALUES (?)", ("gry",)
)
cursor.lastrowid   # 2

conn.execute(
    "INSERT INTO products (name, price, category_id) VALUES (?, ?, ?)",
    ("Wiedźmin", 39.9, 1)
)
conn.execute("SELECT * FROM products").fetchall()
# [(1, 'Wiedźmin', 39.9, 0, 1)] — stock dostał DEFAULT 0
```

Zawsze wymieniaj kolumny w nawiasie — wtedy kolejność wartości jest jasna, a pominięte kolumny
dostają wartość domyślną. Wiele wierszy wstawisz naraz przez `executemany`:

```python
conn.executemany(
    "INSERT INTO products (name, price, stock, category_id) "
    "VALUES (?, ?, ?, ?)",
    [
        ("Solaris", 34.99, 5, 1),
        ("Catan", 159.0, 2, 2),
        ("Dixit", 119.0, 0, 2)
    ],
)
conn.commit()
```

Teraz tabela `products` wygląda tak:

| id | name | price | stock | category_id |
|---|---|---|---|---|
| 1 | Wiedźmin | 39.9 | 0 | 1 |
| 2 | Solaris | 34.99 | 5 | 1 |
| 3 | Catan | 159.0 | 2 | 2 |
| 4 | Dixit | 119.0 | 0 | 2 |

## UPDATE — zmiana wierszy

`UPDATE` zmienia kolumny z `SET` we wszystkich wierszach, które spełniają `WHERE`. Po prawej stronie
`=` możesz użyć starej wartości kolumny. `cursor.rowcount` mówi, ile wierszy się zmieniło:

```python
cursor = conn.execute(
    "UPDATE products SET price = ROUND(price * 0.9, 2) "
    "WHERE category_id = ?",
    (2,)
)
cursor.rowcount   # 2 — przecena gier o 10%: Catan 143.1, Dixit 107.1

cursor = conn.execute(
    "UPDATE products SET stock = stock + ? WHERE name = ?",
    (10, "Dixit")
)
cursor.rowcount   # 1
cursor = conn.execute(
    "UPDATE products SET stock = stock + ? WHERE name = ?",
    (10, "Monopoly")
)
cursor.rowcount   # 0 — nie ma takiego produktu, ale błędu też nie ma!
```

`UPDATE`, który nie trafił w żaden wiersz, nie jest błędem — jeśli wiersz **musiał** istnieć,
sprawdź `rowcount` i zgłoś wyjątek samodzielnie.

## DELETE — usuwanie wierszy

```python
cursor = conn.execute("DELETE FROM products WHERE stock = 0")
cursor.rowcount   # 1 — zniknął Wiedźmin; Dixit ma już 10 sztuk
```

`UPDATE` i `DELETE` **bez `WHERE`** działają na wszystkich wierszach tabeli. Baza nie zapyta,
czy na pewno.

## RETURNING — wynik prosto z modyfikacji

Dopisane na końcu `RETURNING` sprawia, że `INSERT`, `UPDATE` albo `DELETE` zwraca wiersze jak
`SELECT` — np. nową wartość kolumny. Nie trzeba wtedy drugiego zapytania:

```python
conn.execute(
    "UPDATE products SET stock = stock - 1 WHERE name = ? "
    "RETURNING stock",
    ("Solaris",)
).fetchone()
# (4,)
conn.execute(
    "UPDATE products SET stock = stock - 1 WHERE name = ? "
    "RETURNING stock",
    ("Monopoly",)
).fetchone()
# None — żaden wiersz się nie zmienił
```

Zmieniając kilka wierszy z `RETURNING`, odbierz wszystkie przez `fetchall()` — dopóki zapytanie
ma nieodebrane wiersze, `commit()` zgłosi błąd „SQL statements in progress”.

## Złamane ograniczenie: IntegrityError

Gdy instrukcja złamałaby ograniczenie, baza jej nie wykona i zgłosi `sqlite3.IntegrityError`:

| instrukcja | komunikat |
|---|---|
| druga kategoria `'gry'` | `UNIQUE constraint failed: categories.name` |
| produkt z `name = None` | `NOT NULL constraint failed: products.name` |
| produkt z ceną `0` | `CHECK constraint failed: price > 0` |
| produkt z `category_id = 99` | `FOREIGN KEY constraint failed` |
| `DELETE` kategorii, która ma produkty | `FOREIGN KEY constraint failed` |

Kod, który korzysta z Twojej funkcji, nie powinien znać szczegółów `sqlite3`. Złap więc
`IntegrityError` i zgłoś wyjątek, który ma sens w Twojej dziedzinie (`raise ... from` z modułu 03
zachowuje oryginalną przyczynę):

```python
def add_category(conn, name):
    try:
        cursor = conn.execute(
            "INSERT INTO categories (name) VALUES (?)", (name,)
        )
    except sqlite3.IntegrityError as exc:
        raise ValueError(f"kategoria {name!r} już istnieje") from exc
    conn.commit()
    return cursor.lastrowid

add_category(conn, "puzzle")
# 3
add_category(conn, "puzzle")
# ValueError: kategoria 'puzzle' już istnieje
```

Nie sprawdzaj duplikatu wcześniejszym `SELECT`-em: między `SELECT` a `INSERT` ktoś inny mógłby
dodać ten sam wiersz. Ograniczenie w bazie działa zawsze. Jeśli musisz odróżnić rodzaje błędów,
wyjątek ma atrybut `sqlite_errorname`, np. `'SQLITE_CONSTRAINT_UNIQUE'` albo
`'SQLITE_CONSTRAINT_CHECK'`.

### Instrukcja wykonuje się w całości albo wcale

Każda instrukcja jest niepodzielna. Weź stany `[('Solaris', 4), ('Catan', 2), ('Dixit', 10)]`
i spróbuj zdjąć 3 sztuki wszystkiego:

```python
conn.execute("UPDATE products SET stock = stock - 3")
# IntegrityError: CHECK constraint failed: stock >= 0
conn.execute("SELECT name, stock FROM products").fetchall()
# [('Solaris', 4), ('Catan', 2), ('Dixit', 10)] — bez zmian,
# także dla Solarisa i Dixita
```

Catan zszedłby poniżej zera, więc baza cofnęła całe polecenie — nie ma „połowy” `UPDATE`.

## ON DELETE — co z wierszami podrzędnymi

Co ma się stać z produktami, gdy usuwasz ich kategorię? Decyduje o tym dopisek przy kluczu obcym:

| zapis | po usunięciu wiersza nadrzędnego |
|---|---|
| (brak) | błąd `FOREIGN KEY constraint failed`, dopóki istnieją wiersze podrzędne |
| `ON DELETE CASCADE` | wiersze podrzędne są usuwane razem z nim |
| `ON DELETE SET NULL` | klucz obcy w wierszach podrzędnych dostaje `NULL` |

Komentarze bez wpisu nie mają sensu, więc tu pasuje `CASCADE`:

```python
blog = sqlite3.connect(":memory:")
blog.execute("PRAGMA foreign_keys = ON")
blog.executescript("""
    CREATE TABLE posts (id INTEGER PRIMARY KEY, title TEXT NOT NULL);
    CREATE TABLE comments (
        id INTEGER PRIMARY KEY,
        post_id INTEGER NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
        body TEXT NOT NULL
    );
    INSERT INTO posts VALUES (1, 'Pierwszy wpis'), (2, 'Drugi wpis');
    INSERT INTO comments (post_id, body) VALUES
        (1, 'Super!'), (1, 'Dzięki'), (2, 'Hmm');
""")
cursor = blog.execute("DELETE FROM posts WHERE id = ?", (1,))
cursor.rowcount
# 1 — liczy tylko usunięte wpisy
blog.execute("SELECT post_id, body FROM comments").fetchall()
# [(2, 'Hmm')]
```

## Zatwierdzanie zmian: commit()

Moduł `sqlite3` przed pierwszym `INSERT`, `UPDATE` albo `DELETE` sam otwiera **transakcję**.
Zmiany od razu widać w tym samym połączeniu, ale na stałe (dla innych połączeń i po zamknięciu
bazy) zapisuje je dopiero `conn.commit()`. Na razie wywołuj `commit()` na końcu każdej funkcji,
która coś zmienia — dlaczego to takie ważne i co robi `rollback()`, pokaże lekcja 06.

## Typowe błędy

**`UPDATE` albo `DELETE` bez `WHERE`** — zmienia wszystkie wiersze tabeli:

```sql
-- ❌ wszystkie produkty po 9.99
UPDATE products SET price = 9.99
-- ✅ tylko jeden
UPDATE products SET price = 9.99 WHERE id = ?
```

**Klucze obce bez `PRAGMA`** — bez włączenia SQLite przyjmuje wiersze wskazujące na nieistniejące
rekordy i ignoruje `ON DELETE CASCADE`:

```python
# ❌ klucze obce nie działają
conn = sqlite3.connect("shop.db")
# ✅
conn = sqlite3.connect("shop.db")
conn.execute("PRAGMA foreign_keys = ON")
```

**Nieistniejący wiersz uznany za sukces** — `UPDATE ... WHERE id = 99` nie zgłasza błędu, tylko
zmienia 0 wierszy:

```python
# ❌ cisza — nikt się nie dowie
conn.execute("UPDATE products SET stock = 0 WHERE id = ?", (99,))

# ✅
cursor = conn.execute(
    "UPDATE products SET stock = 0 WHERE id = ?", (99,)
)
if cursor.rowcount == 0:
    raise LookupError("nie ma produktu o id 99")
```

**Sprawdzanie duplikatu `SELECT`-em zamiast `UNIQUE`** — dwa równoległe zapisy przejdą oba,
bo każdy sprawdził, zanim drugi zdążył wstawić:

```python
# ❌
if conn.execute(
    "SELECT 1 FROM categories WHERE name = ?", (name,)
).fetchone() is None:
    conn.execute("INSERT INTO categories (name) VALUES (?)", (name,))
# ✅ UNIQUE w tabeli + try/except sqlite3.IntegrityError
```

**Zbyt szeroki `except`** — `except Exception` zamieni każdy błąd (także literówkę w SQL,
czyli `OperationalError`) na „już istnieje”:

```python
except Exception as exc:                 # ❌ ukrywa prawdziwe błędy
except sqlite3.IntegrityError as exc:    # ✅ tylko złamane ograniczenia
```

## Zadanie

Napisz cztery funkcje do obsługi klubu biegacza. Klub ma tabelę członków i tabelę zapisów
na zawody:

```sql
CREATE TABLE members (
    id INTEGER PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    points INTEGER NOT NULL DEFAULT 0 CHECK (points >= 0)
);
CREATE TABLE registrations (
    id INTEGER PRIMARY KEY,
    member_id INTEGER NOT NULL REFERENCES members(id) ON DELETE CASCADE,
    event TEXT NOT NULL,
    UNIQUE (member_id, event)
);
```

1. **`create_schema(conn)`** — utwórz w pustej bazie obie tabele **dokładnie** z tymi kolumnami
   (w tej kolejności) i ograniczeniami oraz włącz klucze obce w połączeniu `conn`.
   Testy sprawdzą m.in., że duplikat e-maila, brak imienia, ujemne punkty, zapis nieistniejącego
   członka i drugi zapis tego samego członka na te same zawody kończą się `sqlite3.IntegrityError`,
   a usunięcie członka usuwa jego zapisy.

Pozostałe funkcje testy uruchamiają na **własnej** bazie z powyższym schematem i włączonymi kluczami
obcymi (są w niej trzej członkowie z id 1–3), więc możesz je pisać niezależnie od punktu 1.
Każda funkcja, która coś zmienia, kończy się `conn.commit()`.

2. **`add_member(conn, email, name)`** — dodaje członka (punkty: domyślne 0) i zwraca jego `id`.
   E-mail zapisz bez spacji na brzegach i małymi literami, imię — bez spacji na brzegach:
   `add_member(conn, "  Ewa@Example.COM ", " Ewa ")` zapisuje `("ewa@example.com", "Ewa")`.
   Zajęty e-mail (także różniący się tylko wielkością liter albo spacjami) → `ValueError`,
   a tabela zostaje bez zmian. `email` albo `name` niebędące napisem → `TypeError`.
3. **`add_points(conn, member_id, points)`** — dodaje członkowi `points` punktów (wartość ujemna
   odejmuje) i zwraca jego **nową** liczbę punktów. Nieistniejący członek → `LookupError`.
   Gdyby punktów zrobiło się mniej niż 0 → `ValueError`, a punkty zostają bez zmian (dokładnie 0
   jest dozwolone). `member_id` albo `points` niebędące `int` (także `bool`) → `TypeError`.
4. **`remove_member(conn, member_id)`** — usuwa członka; jego zapisy na zawody znikają razem z nim.
   Zwraca `True`, jeśli członek istniał, a `False`, jeśli nie było takiego `id` (wtedy nic się
   nie zmienia). `member_id` niebędące `int` (także `bool`) → `TypeError`.
