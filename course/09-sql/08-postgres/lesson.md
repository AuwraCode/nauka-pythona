# PostgreSQL: kontener, psycopg i różnice

SQLite to biblioteka i jeden plik — świetna do aplikacji na jednym komputerze, testów i małych
stron. **PostgreSQL** to **serwer** bazy danych: działa jako osobny program, a łączy się z nim
wielu klientów naraz, także przez sieć. Wielu użytkowników może jednocześnie zapisywać dane,
typy są ścisłe, są konta i uprawnienia, typy `jsonb`, `timestamptz` czy tablice. Większość
aplikacji webowych (jak te z FastAPI z modułu 08) trzyma dane właśnie w PostgreSQL.

Testy w tej lekcji nie uruchamiają PostgreSQL — teorię możesz przećwiczyć u siebie, a zadanie
sprawdza przenośny kod na SQLite i na „udawanym” sterowniku (szczegóły w treści zadania).

## PostgreSQL w kontenerze

Zamiast instalować serwer w systemie, uruchom go w **kontenerze** Dockera: każdy projekt ma
własną bazę w wybranej wersji, a po skończonej pracy wszystko znika jednym poleceniem.
Działa tak samo na macOS (Docker Desktop albo OrbStack), Windowsie (Docker Desktop z WSL 2)
i Linuksie (Docker Engine).

W folderze projektu utwórz plik `compose.yaml`:

```yaml
services:
  db:
    image: postgres:17
    environment:
      POSTGRES_USER: app
      # tylko do lokalnej nauki — prawdziwych haseł
      # nie wpisuj do repozytorium
      POSTGRES_PASSWORD: secret
      POSTGRES_DB: app
    ports:
      # port komputera : port w kontenerze
      - "5432:5432"
    volumes:
      # dane przeżyją wyłączenie kontenera
      - pgdata:/var/lib/postgresql/data

volumes:
  pgdata:
```

| polecenie | co robi |
|---|---|
| `docker compose up -d` | pobiera obraz (za pierwszym razem) i uruchamia bazę w tle |
| `docker compose ps` | pokazuje, czy kontener działa |
| `docker compose logs db` | logi serwera — szukaj `database system is ready to accept connections` |
| `docker compose exec db psql -U app -d app` | konsola SQL w kontenerze (`\dt` — lista tabel, `\q` — wyjście) |
| `docker compose down` | zatrzymuje i usuwa kontener; dane zostają w wolumenie `pgdata` |
| `docker compose down -v` | to samo, ale usuwa też dane |

Jeśli port 5432 jest zajęty (np. przez PostgreSQL zainstalowany w systemie), wpisz `"5433:5432"`
i łącz się na port 5433. Od obrazu `postgres:18` wolumen montuje się w `/var/lib/postgresql`
(bez `/data`) — obraz trzyma tam dane w podkatalogu z numerem wersji.

## psycopg — sterownik dla Pythona

Do PostgreSQL łączysz się sterownikiem **psycopg** (wersja 3). W projekcie dodasz go przez
`uv add "psycopg[binary]"` — wariant `binary` zawiera gotową bibliotekę klienta, więc nic nie
trzeba kompilować. (W środowisku tego kursu psycopg nie jest zainstalowany — poniższy kod
uruchomisz we własnym projekcie, z bazą z kontenera.)

```python
import psycopg

# użytkownik:hasło@host:port/baza
DSN = "postgresql://app:secret@localhost:5432/app"

with psycopg.connect(DSN) as conn:
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                title text NOT NULL,
                priority integer NOT NULL
                    CHECK (priority BETWEEN 1 AND 3),
                done boolean NOT NULL DEFAULT false
            )
        """)
        cur.execute(
            "INSERT INTO tasks (title, priority) VALUES (%s, %s) "
            "RETURNING id",
            ("Kupić mleko", 2),
        )
        task_id = cur.fetchone()[0]
        cur.execute(
            "SELECT id, title, done FROM tasks WHERE id = %s",
            (task_id,)
        )
        print(cur.fetchone())
        # krotka (id, tytuł, False) — done to prawdziwy bool
# koniec bloku: commit (albo rollback, jeśli poleciał wyjątek)
# i zamknięcie połączenia
```

Najważniejsze różnice w samym sterowniku:

- placeholder to **`%s`** (a nazwany: `%(title)s` ze słownikiem) — nie `?`,
- psycopg, tak jak `sqlite3`, sam otwiera transakcję — ale już przed **pierwszym** poleceniem,
  także przed `SELECT`. Bez `commit()` zmiany przepadną,
- `with psycopg.connect(...) as conn:` zatwierdza (albo cofa) transakcję **i zamyka** połączenie,
  a `with conn:` w `sqlite3` tylko zatwierdza albo cofa,
- kursor psycopg jest menedżerem kontekstu (`with conn.cursor() as cur:`), kursor `sqlite3` — nie,
- wiersze jako słowniki: `conn.cursor(row_factory=psycopg.rows.dict_row)`,
- błędy mają własne klasy, np. `psycopg.errors.UniqueViolation` (podklasa `psycopg.IntegrityError`).
  To nie są te same klasy co w `sqlite3` — `except sqlite3.IntegrityError` nie złapie błędu z psycopg.

W prawdziwej aplikacji adresu z hasłem nie wpisuje się w kod — czyta się go ze zmiennej środowiskowej,
np. `os.environ["DATABASE_URL"]`.

## Różnice w SQL

| | SQLite | PostgreSQL |
|---|---|---|
| automatyczne id | `INTEGER PRIMARY KEY` | `GENERATED ALWAYS AS IDENTITY` (starszy zapis: `SERIAL`) |
| id nowego wiersza | `cursor.lastrowid` albo `RETURNING id` | `RETURNING id` |
| typy | luźne: do kolumny `INTEGER` wejdzie `'abc'` | ścisłe: `'abc'` w kolumnie `integer` to błąd |
| prawda / fałsz | `1` / `0` | typ `boolean` |
| daty | tekst `'RRRR-MM-DD'` | `date`, `timestamp`, `timestamptz` |
| kwoty | `INTEGER` w groszach | `numeric(10, 2)` albo `integer` w groszach |
| `LIKE` | bez wielkości liter (A–Z) | z wielkością liter; bez — `ILIKE` |
| kolumna spoza `GROUP BY` | przypadkowa wartość z grupy | błąd |
| klucze obce | trzeba włączyć (`PRAGMA foreign_keys = ON`) | działają zawsze |
| zapis równoległy | jedno połączenie naraz | wiele naraz |

Luźne typy SQLite łatwo sprawdzić:

```python
import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE loose (n INTEGER)")
conn.execute(
    "INSERT INTO loose VALUES (?), (?), (?)", ("12", "abc", 3.5)
)
conn.execute("SELECT n, typeof(n) FROM loose").fetchall()
# [(12, 'integer'), ('abc', 'text'), (3.5, 'real')]
# — '12' zamienione na liczbę, 'abc' przyjęte bez błędu
```

PostgreSQL odrzuciłby `'abc'`. SQLite od wersji 3.37 ma tabele `STRICT` (`CREATE TABLE ... ( ... ) STRICT`),
które też to odrzucają: `cannot store TEXT value in INTEGER column`.

## Co działa tak samo: RETURNING i ON CONFLICT

Dwie rzeczy z PostgreSQL ma także SQLite — i to w tej samej składni, więc kod z nimi jest przenośny.

**`RETURNING`** oddaje kolumny zmienionych wierszy (lekcja 04). To przenośny sposób na id nowego
wiersza — `lastrowid` to rozszerzenie `sqlite3`, w PostgreSQL nie daje id.

**`ON CONFLICT`** („upsert”) mówi, co zrobić, gdy `INSERT` złamałby `UNIQUE` albo klucz główny.
`excluded` to wiersz, który próbowano wstawić:

```python
conn.executescript("""
    CREATE TABLE stock (sku TEXT PRIMARY KEY,
                        quantity INTEGER NOT NULL);
    CREATE TABLE tags (id INTEGER PRIMARY KEY,
                       name TEXT NOT NULL UNIQUE);
""")
add_stock = """
    INSERT INTO stock (sku, quantity) VALUES (?, ?)
    ON CONFLICT (sku) DO UPDATE
        SET quantity = quantity + excluded.quantity
    RETURNING quantity
"""
conn.execute(add_stock, ("ABC-1", 5)).fetchone()
# (5,) — nowy wiersz
conn.execute(add_stock, ("ABC-1", 3)).fetchone()
# (8,) — konflikt: 5 + 3

ignore = """
    INSERT INTO tags (name) VALUES (?)
    ON CONFLICT (name) DO NOTHING RETURNING id
"""
conn.execute(ignore, ("dom",)).fetchall()
# [(1,)]
conn.execute(ignore, ("dom",)).fetchall()
# [] — przy konflikcie DO NOTHING nie zwraca wiersza
```

Ostatni przykład to pułapka: jeśli potrzebujesz id także istniejącego wiersza, `DO NOTHING`
nie wystarczy — trzeba zamiast tego wykonać `DO UPDATE`, choćby „pusty”, ustawiający kolumnę na
tę samą wartość, a wtedy `RETURNING` zwraca wiersz zawsze. W PostgreSQL każdy taki `INSERT`
zużywa też kolejny numer z licznika id, nawet gdy skończy się konfliktem — w id bywają dziury,
więc nigdy nie zakładaj, że idą po kolei.

## DB-API: wspólny język sterowników

Sterowniki baz w Pythonie trzymają się standardu **DB-API 2.0** (PEP 249). Kod, który korzysta
tylko z niego, zadziała z każdą bazą:

| standard | co robi |
|---|---|
| `conn.cursor()` | nowy kursor |
| `cursor.execute(sql, params)` | wykonuje zapytanie z parametrami |
| `cursor.fetchone()`, `fetchmany(n)`, `fetchall()` | odbiera wiersze |
| `cursor.rowcount`, `cursor.description` | liczba zmienionych wierszy, opis kolumn |
| `cursor.close()` | zamyka kursor |
| `conn.commit()`, `conn.rollback()`, `conn.close()` | transakcje i zamknięcie |
| `sqlite3.paramstyle`, `psycopg.paramstyle` | rodzaj placeholderów sterownika |

Poza standardem są: `conn.execute(...)` (skrót z `sqlite3`; psycopg 3 ma własny, a starszy
psycopg2 — żadnego), wynik `cursor.execute()` (standard go **nie określa**: `sqlite3`
i psycopg 3 zwracają kursor, psycopg2 — `None`, więc `cursor.execute(...).fetchone()` nie jest
przenośne) i `cursor.lastrowid`. Kursor zamkniesz przenośnie przez `contextlib.closing`:

```python
from contextlib import closing

# działa i dla sqlite3, i dla psycopg
with closing(conn.cursor()) as cursor:
    cursor.execute("SELECT COUNT(*) FROM tags")
    count = cursor.fetchone()[0]
```

`sqlite3.paramstyle` to `'qmark'` (`?`). psycopg deklaruje `'pyformat'`, czyli `%(nazwa)s`, ale
przyjmuje też pozycyjne `%s` — styl, który DB-API nazywa `'format'`.

### Jedno zapytanie, dwa style

Zapytanie napisane z `?` da się przerobić na styl psycopg, ale zwykłe `replace("?", "%s")` nie
wystarczy. psycopg w zapytaniu z parametrami traktuje specjalnie **każdy** znak `%` — także
wewnątrz napisu w apostrofach — więc dosłowny procent trzeba podwoić (`%%`). Z kolei `?` wewnątrz
napisu `'...'` to zwykły znak, a nie placeholder. Apostrof wewnątrz napisu zapisuje się w SQL
podwójnie: `'it''s'`.

| styl `qmark` (sqlite3) | styl `format` (psycopg) |
|---|---|
| `WHERE id = ?` | `WHERE id = %s` |
| `WHERE title LIKE 'Kup%' AND priority = ?` | `WHERE title LIKE 'Kup%%' AND priority = %s` |
| `SELECT 'Co?', ?` | `SELECT 'Co?', %s` |
| `SELECT 100 % 7` | `SELECT 100 %% 7` |

Podwaja się tylko `%` w **treści zapytania**. Wartości parametrów (np. wzorzec `"Kup%"` podany
przez `%s`) przekazuje się bez zmian.

## Typowe błędy

**`?` w psycopg** — psycopg nie zna tego placeholdera i odrzuci zapytanie:

```python
cur.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))    # ❌
cur.execute("SELECT * FROM tasks WHERE id = %s", (task_id,))   # ✅
```

**Operator `%` zamiast parametru** — wygląda podobnie, ale to zwykłe formatowanie napisu,
czyli SQL injection jak z f-stringiem:

```python
# ❌ wartość wklejona w SQL
cur.execute("SELECT * FROM tasks WHERE title = '%s'" % title)
# ✅ wartość osobno
cur.execute("SELECT * FROM tasks WHERE title = %s", (title,))
```

**Dosłowny `%` w zapytaniu z parametrami** — psycopg uzna `%'` za zepsuty placeholder:

```python
# ❌
cur.execute(
    "SELECT * FROM tasks WHERE title LIKE 'Kup%' AND priority = %s",
    (2,)
)

# ✅
cur.execute(
    "SELECT * FROM tasks WHERE title LIKE 'Kup%%' AND priority = %s",
    (2,)
)

# ✅ wzorzec jako parametr
cur.execute(
    "SELECT * FROM tasks WHERE title LIKE %s AND priority = %s",
    ("Kup%", 2)
)
```

**Łańcuch na wyniku `execute()`** — w psycopg2 `execute()` zwraca `None`:

```python
# ❌ AttributeError: 'NoneType' object has no attribute 'fetchone'
row = cur.execute(sql, params).fetchone()
# ✅
cur.execute(sql, params)
row = cur.fetchone()
```

**`lastrowid` zamiast `RETURNING`** — to rozszerzenie `sqlite3`; w PostgreSQL nie daje id nowego wiersza:

```python
# ❌
cur.execute(
    "INSERT INTO tasks (title, priority) VALUES (%s, %s)",
    ("Mleko", 2)
)
cur.lastrowid

# ✅
cur.execute(
    "INSERT INTO tasks (title, priority) VALUES (%s, %s) RETURNING id",
    ("Mleko", 2)
)
task_id = cur.fetchone()[0]
```

## Zadanie

Napisz przenośne funkcje do listy zadań, które działają i z `sqlite3`, i z psycopg. Funkcje 2–4
dostają połączenie DB-API `conn` oraz `paramstyle`: `"qmark"` (sqlite3, `?`) albo `"format"`
(psycopg, `%s`). Schemat (w wersji SQLite; w PostgreSQL `id` byłoby `GENERATED ALWAYS AS IDENTITY`):

```sql
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    priority INTEGER NOT NULL CHECK (priority BETWEEN 1 AND 3),
    done BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE TABLE tags (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
```

**Jak sprawdzają testy.** PostgreSQL nie jest potrzebny: funkcje 2–4 testy uruchamiają dwa razy —
na prawdziwym połączeniu `sqlite3` z `"qmark"` i na **udawanym połączeniu w stylu psycopg**
z `"format"`. Udawane połączenie ma tylko metody z DB-API (`cursor()`, `commit()`, `rollback()` —
bez `conn.execute`). Jego `cursor.execute(sql, params)` przyjmuje wyłącznie `%s`, wymaga `%%` dla
dosłownego procentu, zgłasza błąd dla `?` poza napisem i — jak psycopg2 — zwraca `None`. Testy
sprawdzają też, czy każdy kursor został zamknięty, czy zmiany są zatwierdzone (`commit()`)
i czy wartości idą jako parametry, a nie w treści SQL.

1. **`adapt_query(sql, paramstyle)`** — zamienia zapytanie napisane z `?` na podany styl.
   `"qmark"` → zapytanie bez zmian. `"format"` → każde `?` **poza** napisem w apostrofach zamienia
   na `%s`, a **każdy** znak `%` (także wewnątrz napisu) na `%%`; `?` wewnątrz napisu zostaje.
   Napis zaczyna się i kończy apostrofem, a `''` w środku to apostrof wewnątrz napisu
   (`"SELECT 'it''s ?', ?"` → `"SELECT 'it''s ?', %s"`). Przykłady z tabeli w części „Jedno
   zapytanie, dwa style” są w testach. `sql` niebędące napisem → `TypeError`; `paramstyle` inne
   niż dokładnie `"qmark"` albo `"format"` → `ValueError`.
2. **`add_task(conn, paramstyle, title, priority=2)`** — dodaje zadanie (z `done` domyślnym) i zwraca
   jego `id` odebrane przez `RETURNING id`. Tytuł zapisz bez spacji na brzegach, dokładnie tak,
   jak przyszedł (także z `%` i apostrofami). `title` niebędące napisem albo `priority` niebędące
   `int` (także `bool`) → `TypeError`; pusty tytuł (po `strip()`), `priority` spoza 1–3 albo nieznany
   `paramstyle` → `ValueError` — w każdym z tych przypadków do bazy nic nie trafia.
3. **`get_or_create_tag(conn, paramstyle, name)`** — zwraca `id` tagu o nazwie `name`; jeśli
   takiego nie ma, najpierw go tworzy (jednym `INSERT ... ON CONFLICT ... RETURNING id`). Nazwę
   zapisz bez spacji na brzegach i małymi literami: `"  PRACA "` to istniejący tag `"praca"`.
   Tag nigdy nie może się zdublować. `name` niebędące napisem → `TypeError`, pusta nazwa → `ValueError`.
4. **`open_tasks(conn, paramstyle, max_priority=3)`** — lista krotek `(id, tytuł, priorytet)` zadań
   **niezrobionych** (`done` fałszywe) o priorytecie co najwyżej `max_priority`, posortowana po
   priorytecie, a potem po `id`. `max_priority` niebędące `int` (także `bool`) → `TypeError`,
   spoza 1–3 → `ValueError`.

Każdą funkcję, która zmienia dane, zakończ `conn.commit()`, a każdy kursor zamknij (`contextlib.closing`).
