# JOIN: łączenie tabel

Dane o kliencie (imię, miasto) można by dopisywać do każdego jego zamówienia, ale wtedy
zmiana miasta oznacza poprawianie wielu wierszy — i łatwo o niespójność. Dlatego dane
dzieli się na tabele, a łączy je **kluczami**:

- **klucz główny** (`id`) jednoznacznie identyfikuje wiersz w tabeli,
- **klucz obcy** (`customer_id` w tabeli `orders`) wskazuje wiersz w innej tabeli.

Jeden klient może mieć wiele zamówień, a każde zamówienie ma jednego klienta — to relacja
**jeden do wielu**. Przykłady w tej lekcji korzystają z dwóch tabel:

**customers**

| id | name | city |
|---|---|---|
| 1 | Anna | Kraków |
| 2 | Bartek | Gdańsk |
| 3 | Celina | Kraków |
| 4 | Dawid | Poznań |

**orders**

| id | customer_id | ordered_on | amount |
|---|---|---|---|
| 1 | 1 | 2024-03-01 | 120.0 |
| 2 | 1 | 2024-03-15 | 35.9 |
| 3 | 2 | 2024-03-02 | 899.99 |
| 4 | 3 | 2024-04-10 | 230.0 |

```python
import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript("""
    CREATE TABLE customers (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        city TEXT NOT NULL
    );
    CREATE TABLE orders (
        id INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL REFERENCES customers(id),
        ordered_on TEXT NOT NULL,
        amount REAL NOT NULL
    );
    INSERT INTO customers (id, name, city) VALUES
        (1, 'Anna', 'Kraków'), (2, 'Bartek', 'Gdańsk'),
        (3, 'Celina', 'Kraków'), (4, 'Dawid', 'Poznań');
    INSERT INTO orders (id, customer_id, ordered_on, amount) VALUES
        (1, 1, '2024-03-01', 120.0), (2, 1, '2024-03-15', 35.9),
        (3, 2, '2024-03-02', 899.99), (4, 3, '2024-04-10', 230.0);
""")
```

`executescript` wykonuje kilka poleceń naraz. Nie przyjmuje parametrów, więc nadaje się tylko do
stałych skryptów — dane od użytkownika zawsze idą przez `execute` z `?`.

## INNER JOIN — krok po kroku

`JOIN` (pełna nazwa: `INNER JOIN`) skleja wiersze dwóch tabel, które spełniają warunek z `ON`:

```sql
SELECT customers.name, orders.id, orders.amount
FROM orders
JOIN customers ON customers.id = orders.customer_id
ORDER BY orders.id
```

Dla każdego zamówienia baza szuka klienta, którego `id` równa się `customer_id`:

| zamówienie | `customer_id` | pasujący klient | wiersz wyniku |
|---|---|---|---|
| 1 | 1 | Anna | ('Anna', 1, 120.0) |
| 2 | 1 | Anna | ('Anna', 2, 35.9) |
| 3 | 2 | Bartek | ('Bartek', 3, 899.99) |
| 4 | 3 | Celina | ('Celina', 4, 230.0) |

Anna występuje dwa razy, bo ma dwa zamówienia. Dawida nie ma wcale — `INNER JOIN` zostawia
tylko wiersze, które **mają parę** po obu stronach.

### Aliasy

Zamiast pełnych nazw tabel używa się krótkich aliasów. Po złączeniu można filtrować i sortować
po kolumnach z obu tabel:

```sql
SELECT c.name, o.id, o.amount
FROM orders AS o
JOIN customers AS c ON c.id = o.customer_id
WHERE c.city = 'Kraków'
ORDER BY o.amount DESC
-- [('Celina', 4, 230.0), ('Anna', 1, 120.0), ('Anna', 2, 35.9)]
```

Złączenia można łączyć w łańcuch: `FROM a JOIN b ON ... JOIN c ON ...` — przykład niżej,
w części o relacji wiele do wielu.

## LEFT JOIN — wszystkie wiersze z lewej tabeli

`LEFT JOIN` zostawia **każdy** wiersz z tabeli po lewej (tej z `FROM`). Jeśli nie ma pary,
kolumny z prawej tabeli dostają `NULL`:

```sql
SELECT c.name, o.id, o.amount
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.id
ORDER BY c.id, o.id
```

| name | o.id | o.amount |
|---|---|---|
| Anna | 1 | 120.0 |
| Anna | 2 | 35.9 |
| Bartek | 3 | 899.99 |
| Celina | 4 | 230.0 |
| Dawid | NULL | NULL |

Kolejność tabel ma znaczenie: lewa tabela to ta, z której chcesz mieć **wszystkie** wiersze.
Dzięki `NULL`-om łatwo znaleźć wiersze bez pary:

```sql
SELECT c.name
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.id
WHERE o.id IS NULL
-- [('Dawid',)] — klienci bez żadnego zamówienia
```

## LEFT JOIN i GROUP BY — liczenie z zerami

Chcesz liczbę zamówień **każdego** klienta, także tych bez zamówień. Porównaj `COUNT(*)`
i `COUNT(o.id)`:

```sql
SELECT c.name, COUNT(*)
FROM customers AS c LEFT JOIN orders AS o ON o.customer_id = c.id
GROUP BY c.id ORDER BY c.name
-- [('Anna', 2), ('Bartek', 1), ('Celina', 1),
--  ('Dawid', 1)]   ← Dawid ma 1?!

SELECT c.name, COUNT(o.id), COALESCE(SUM(o.amount), 0)
FROM customers AS c LEFT JOIN orders AS o ON o.customer_id = c.id
GROUP BY c.id ORDER BY c.name
-- [('Anna', 2, 155.9), ('Bartek', 1, 899.99), ('Celina', 1, 230.0),
--  ('Dawid', 0, 0)]
```

Po `LEFT JOIN` Dawid ma **jeden wiersz** — ten z `NULL`-ami. `COUNT(*)` liczy wiersze, więc daje 1.
`COUNT(o.id)` liczy wartości różne od `NULL`, więc daje 0. Grupuj po `c.id`, a nie po `c.name` —
dwóch różnych klientów o tym samym imieniu to nadal dwie osoby.

## Warunek w ON czy w WHERE? — krok po kroku

Teraz liczba zamówień każdego klienta, ale tylko od kwietnia. Warunek na datę można wstawić
w dwa miejsca — i to daje różne wyniki.

**Wersja z `WHERE`:**

```sql
SELECT c.name, COUNT(o.id)
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.id
WHERE o.ordered_on >= '2024-04-01'
GROUP BY c.id
-- [('Celina', 1)]
```

1. `LEFT JOIN` tworzy pięć wierszy (tabelka z poprzedniej sekcji) — Dawid z `NULL`-ami.
2. `WHERE` sprawdza **każdy** z nich: zamówienia Anny i Bartka są z marca, więc odpadają,
   a dla Dawida `NULL >= '2024-04-01'` to „nie wiadomo”, więc też odpada.
3. Zostaje tylko Celina. Klienci z zerem zniknęli — `LEFT JOIN` zamienił się w zwykły `JOIN`.

**Wersja z `ON`:**

```sql
SELECT c.name, COUNT(o.id)
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.id
    AND o.ordered_on >= '2024-04-01'
GROUP BY c.id
ORDER BY c.name
-- [('Anna', 0), ('Bartek', 0), ('Celina', 1), ('Dawid', 0)]
```

Tu warunek decyduje, **które zamówienia pasują** do klienta. Klient bez pasującego zamówienia
i tak zostaje (z `NULL`-ami), bo tak działa `LEFT JOIN`. Wiersze po złączeniu:

| name | o.id | o.ordered_on |
|---|---|---|
| Anna | NULL | NULL |
| Bartek | NULL | NULL |
| Celina | 4 | 2024-04-10 |
| Dawid | NULL | NULL |

Zasada: warunek na prawą tabelę `LEFT JOIN`-a, który ma tylko zawęzić dopasowania,
wpisuj do `ON`. `WHERE` zostaw na warunki, po których wiersz ma zniknąć z wyniku.

### Daty jako tekst

SQLite nie ma osobnego typu daty — daty trzyma się jako tekst `'RRRR-MM-DD'`. Porównanie
tekstów idzie znak po znaku, więc działa poprawnie tylko z zerami wiodącymi:
`'2024-10-01' > '2024-09-30'` to prawda, ale `'2024-10-01' > '2024-9-30'` — fałsz.
Datę z Pythona podajesz przez `?` jak każdy napis.

## Wiele do wielu

Uczeń może chodzić na wiele kursów, a kurs ma wielu uczniów. Taką relację zapisuje się
w **tabeli łączącej**, która trzyma pary kluczy obcych:

```sql
CREATE TABLE students (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE courses (id INTEGER PRIMARY KEY, title TEXT NOT NULL);
CREATE TABLE enrollments (
    student_id INTEGER NOT NULL REFERENCES students(id),
    course_id INTEGER NOT NULL REFERENCES courses(id),
    -- ta sama para nie może wystąpić dwa razy
    PRIMARY KEY (student_id, course_id)
);
INSERT INTO students VALUES (1, 'Ala'), (2, 'Bartek'), (3, 'Celina');
INSERT INTO courses VALUES (1, 'Python'), (2, 'SQL'), (3, 'Docker');
INSERT INTO enrollments VALUES (1, 1), (1, 2), (2, 2), (3, 1), (3, 3);
```

Żeby zobaczyć nazwiska i tytuły, łączysz trzy tabele — tabela łącząca jest w środku:

```sql
SELECT s.name, c.title
FROM enrollments AS e
JOIN students AS s ON s.id = e.student_id
JOIN courses AS c ON c.id = e.course_id
ORDER BY s.name, c.title
-- [('Ala', 'Python'), ('Ala', 'SQL'), ('Bartek', 'SQL'),
--  ('Celina', 'Docker'), ('Celina', 'Python')]
```

## Typowe błędy

**`JOIN` bez `ON`** — SQLite nie zgłosi błędu, tylko połączy każdy wiersz z każdym:

```sql
-- ❌ 16 wierszy (4 × 4)
SELECT c.name, o.id FROM customers AS c
JOIN orders AS o

-- ✅ 4 wiersze
SELECT c.name, o.id FROM customers AS c
JOIN orders AS o ON o.customer_id = c.id
```

**Niejednoznaczna kolumna** — `id` jest w obu tabelach, więc baza nie wie, o które chodzi:

```sql
-- ❌ ambiguous column name: id
SELECT id, name FROM customers
JOIN orders ON orders.customer_id = customers.id

-- ✅
SELECT c.id, c.name FROM customers AS c
JOIN orders AS o ON o.customer_id = c.id
```

**`COUNT(*)` po `LEFT JOIN`** — wiersz z `NULL`-ami też jest wierszem, więc „zero” zamienia się w 1:

```sql
-- ❌ Dawid: 1
SELECT c.name, COUNT(*)
FROM customers AS c LEFT JOIN orders AS o ON ... GROUP BY c.id

-- ✅ Dawid: 0
SELECT c.name, COUNT(o.id)
FROM customers AS c LEFT JOIN orders AS o ON ... GROUP BY c.id
```

**Warunek na prawą tabelę w `WHERE`** — odrzuca wiersze z `NULL`-ami i `LEFT JOIN` przestaje
zostawiać wiersze bez pary:

```sql
-- ❌ znikają klienci bez takich zamówień
LEFT JOIN orders AS o ON o.customer_id = c.id WHERE o.amount > 100
-- ✅ zostają, z COUNT(o.id) = 0
LEFT JOIN orders AS o ON o.customer_id = c.id AND o.amount > 100
```

**Grupowanie po nazwie zamiast po kluczu** — dwie osoby o tym samym imieniu i nazwisku zlewają
się w jeden wiersz, a ich liczby się sumują:

```sql
-- ❌ dwóch klientów „Anna” = jeden wiersz
GROUP BY c.name
-- ✅ każdy klient osobno (w SELECT nadal możesz wypisać c.name)
GROUP BY c.id
```

## Zadanie

Funkcje dostają połączenie `conn` z bazą biblioteki:

```sql
CREATE TABLE readers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL         -- imię i nazwisko
);
CREATE TABLE books (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    author TEXT NOT NULL
);
CREATE TABLE loans (
    id INTEGER PRIMARY KEY,
    book_id INTEGER NOT NULL REFERENCES books(id),
    reader_id INTEGER NOT NULL REFERENCES readers(id),
    loaned_on TEXT NOT NULL,   -- 'RRRR-MM-DD'
    returned_on TEXT           -- NULL = książka jeszcze nie wróciła
);
```

Czytelnicy o tym samym imieniu i nazwisku to **różne osoby** — każdy ma własny wiersz w wyniku.

1. **`loans_of_reader(conn, reader_id)`** — lista krotek `(tytuł, loaned_on, returned_on)`
   wszystkich wypożyczeń czytelnika, od najstarszego; tego samego dnia — alfabetycznie po tytule.
   `returned_on` niezwróconej książki to `None`. Czytelnik bez wypożyczeń albo nieistniejący → `[]`.
   `reader_id` niebędące `int` (także `bool`) → `TypeError`.
2. **`books_on_loan(conn)`** — lista krotek `(tytuł, imię_i_nazwisko_czytelnika, loaned_on)` książek,
   które **jeszcze nie wróciły**, od najstarszego wypożyczenia; tego samego dnia — alfabetycznie po tytule.
   Brak takich książek → `[]`.
3. **`reader_activity(conn, since)`** — lista krotek `(imię_i_nazwisko, liczba_wypożyczeń)` dla
   **wszystkich** czytelników; liczą się wypożyczenia z dnia `since` (napis `'RRRR-MM-DD'`)
   i późniejsze. Czytelnik bez takich wypożyczeń ma `0`. Kolejność: od największej liczby,
   przy remisie — alfabetycznie po imieniu i nazwisku. `since` niebędące napisem → `TypeError`.
4. **`never_borrowed(conn)`** — alfabetyczna lista tytułów (napisów) książek, których nikt
   **nigdy** nie wypożyczył. Gdy tabela `loans` jest pusta — wszystkie tytuły.

Każda funkcja to jedno zapytanie z `JOIN` — nie łącz tabel pętlą w Pythonie.
