# Agregacje i GROUP BY

Do tej pory każdy wiersz wyniku odpowiadał jednemu wierszowi tabeli. **Funkcje agregujące**
robią coś innego: zamieniają wiele wierszy w jedną wartość — liczbę, sumę, średnią.
Z `GROUP BY` policzysz je osobno dla każdej grupy, np. średnią ocen każdego ucznia.

Przykłady w tej lekcji korzystają z tabeli `grades`:

```python
import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("""
    CREATE TABLE grades (
        id INTEGER PRIMARY KEY,
        student TEXT NOT NULL,
        subject TEXT NOT NULL,
        grade INTEGER          -- NULL = nieobecność na sprawdzianie
    )
""")
conn.executemany(
    "INSERT INTO grades (student, subject, grade) VALUES (?, ?, ?)",
    [
        ("Ala", "matematyka", 5),
        ("Ala", "fizyka", 4),
        ("Ala", "historia", None),
        ("Bartek", "matematyka", 3),
        ("Bartek", "fizyka", 2),
        ("Celina", "matematyka", 4),
        ("Celina", "historia", 5),
    ],
)
conn.commit()
```

## Funkcje agregujące

| funkcja | co liczy | `NULL` |
|---|---|---|
| `COUNT(*)` | liczbę wierszy | liczy też wiersze z `NULL` |
| `COUNT(kolumna)` | liczbę wartości w kolumnie | pomija `NULL` |
| `COUNT(DISTINCT kolumna)` | liczbę **różnych** wartości | pomija `NULL` |
| `SUM`, `AVG` | sumę, średnią | pomija `NULL` |
| `MIN`, `MAX` | najmniejszą, największą wartość | pomija `NULL` |

```python
conn.execute(
    "SELECT COUNT(*), COUNT(grade), SUM(grade), AVG(grade), "
    "MIN(grade), MAX(grade) FROM grades"
).fetchone()
# (7, 6, 23, 3.8333333333333335, 2, 5)
```

Wierszy jest 7, ale ocen tylko 6 — nieobecność Ali (`NULL`) nie liczy się do średniej, więc
`AVG` to 23 / 6, a nie 23 / 7. Zapytanie z samymi agregatami (bez `GROUP BY`) zawsze zwraca
**dokładnie jeden wiersz**, więc wystarczy `fetchone()`. Średnią zaokrąglisz funkcją `ROUND`:
`SELECT ROUND(AVG(grade), 2) FROM grades` → `(3.83,)`.

### Agregaty na pustym zbiorze

Co, jeśli `WHERE` nie przepuści żadnego wiersza?

```sql
SELECT COUNT(*), SUM(grade), AVG(grade)
FROM grades
WHERE subject = 'chemia'
-- (0, None, None)
```

`COUNT` zwraca 0, ale `SUM`, `AVG`, `MIN` i `MAX` zwracają `NULL` (w Pythonie `None`) —
z niczego nie da się policzyć średniej. Gdy potrzebujesz zera, użyj `COALESCE(wyrażenie, 0)`:
zwraca pierwszy argument, który nie jest `NULL`:

```sql
SELECT COALESCE(SUM(grade), 0) FROM grades WHERE subject = 'chemia'
-- (0,)
```

## GROUP BY — krok po kroku

`GROUP BY student` dzieli wiersze na grupy o tej samej wartości `student`, a każdy agregat
liczy się osobno dla każdej grupy:

```sql
SELECT student, COUNT(*), COUNT(grade), AVG(grade)
FROM grades
GROUP BY student
```

**Krok 1 — grupowanie.** Wiersze trafiają do „koszyków”:

| grupa | wiersze w grupie (subject, grade) |
|---|---|
| Ala | (matematyka, 5), (fizyka, 4), (historia, NULL) |
| Bartek | (matematyka, 3), (fizyka, 2) |
| Celina | (matematyka, 4), (historia, 5) |

**Krok 2 — agregaty.** Z każdego koszyka powstaje **jeden** wiersz wyniku:

| student | `COUNT(*)` | `COUNT(grade)` | `AVG(grade)` |
|---|---|---|---|
| Ala | 3 | 2 | 4.5 |
| Bartek | 2 | 2 | 2.5 |
| Celina | 2 | 2 | 4.5 |

W `SELECT` może więc stać tylko to, co ma jedną wartość na grupę: kolumny z `GROUP BY`
i agregaty. Po agregacie (albo jego aliasie) możesz sortować:

```sql
SELECT subject, ROUND(AVG(grade), 2) AS avg_grade
FROM grades
GROUP BY subject
ORDER BY avg_grade DESC
-- [('historia', 5.0), ('matematyka', 4.0), ('fizyka', 3.0)]
```

## WHERE a HAVING

Oba filtrują, ale w innym momencie:

- **`WHERE`** działa **przed** grupowaniem i odrzuca pojedyncze wiersze. Nie zna agregatów.
- **`HAVING`** działa **po** grupowaniu i odrzuca całe grupy — warunek zwykle zawiera agregat.

```sql
SELECT student, AVG(grade)
FROM grades
GROUP BY student
HAVING AVG(grade) >= 4
-- [('Ala', 4.5), ('Celina', 4.5)]
```

Pełna kolejność wykonania to `FROM` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `ORDER BY` →
`LIMIT`. Prześledź zapytanie, które ma wszystko naraz — średnie uczniów z co najmniej dwiema
ocenami, bez historii:

```sql
SELECT student, ROUND(AVG(grade), 2) AS avg_grade
FROM grades
WHERE subject <> 'historia'
GROUP BY student
HAVING COUNT(grade) >= 2
ORDER BY avg_grade DESC
```

| krok | co zostaje |
|---|---|
| `FROM grades` | 7 wierszy |
| `WHERE subject <> 'historia'` | 5 wierszy — znikają oba wiersze z historii |
| `GROUP BY student` | Ala: 5, 4 · Bartek: 3, 2 · Celina: 4 |
| `HAVING COUNT(grade) >= 2` | Ala i Bartek — Celina ma już tylko jedną ocenę |
| `SELECT` | (Ala, 4.5), (Bartek, 2.5) |
| `ORDER BY avg_grade DESC` | `[('Ala', 4.5), ('Bartek', 2.5)]` |

Warunek na pojedyncze wiersze (`subject <> 'historia'`) wpisuj do `WHERE`, a warunek na grupę
(`COUNT(grade) >= 2`) — do `HAVING`. Wartość z Pythona podasz w `HAVING` tak samo jak
w `WHERE`: `HAVING COUNT(grade) >= ?`.

## Typowe błędy

**Agregat w `WHERE`** — `WHERE` działa, zanim powstaną grupy, więc nie ma jeszcze czego policzyć:

```sql
-- ❌ OperationalError: misuse of aggregate: COUNT()
SELECT student FROM grades WHERE COUNT(*) >= 2 GROUP BY student
-- ✅
SELECT student FROM grades GROUP BY student HAVING COUNT(*) >= 2
```

**Kolumna spoza `GROUP BY` w `SELECT`** — SQLite nie zgłosi błędu, tylko wstawi wartość
z przypadkowego wiersza grupy (PostgreSQL odrzuci takie zapytanie):

```sql
SELECT student, subject, COUNT(*) FROM grades GROUP BY student
-- ❌ [('Ala', 'matematyka', 3), ...] — Ala ma trzy przedmioty,
-- „matematyka” to przypadek
SELECT student, COUNT(*) FROM grades GROUP BY student   -- ✅
```

**`SUM` z pustego zbioru traktowany jak 0** — to `None`, więc dalsze obliczenia w Pythonie
wybuchną (`None + 1` to `TypeError`):

```sql
-- ❌ (None,)
SELECT SUM(grade) FROM grades WHERE subject = 'chemia'
-- ✅ (0,)
SELECT COALESCE(SUM(grade), 0) FROM grades WHERE subject = 'chemia'
```

**Średnia liczona ręcznie na liczbach całkowitych** — w SQLite `int / int` to dzielenie
całkowite:

```sql
-- ❌ 2
SELECT SUM(grade) / COUNT(grade) FROM grades WHERE student = 'Bartek'
-- ✅ 2.5
SELECT AVG(grade) FROM grades WHERE student = 'Bartek'
```

**`COUNT(*)` zamiast `COUNT(kolumna)`** — `COUNT(*)` liczy także wiersze z `NULL`, więc nieobecność
wlicza się do „liczby ocen”:

```sql
-- ❌ Ala: 3 (z nieobecnością)
SELECT student, COUNT(*) FROM grades GROUP BY student
-- ✅ Ala: 2 oceny
SELECT student, COUNT(grade) FROM grades GROUP BY student
```

## Zadanie

Funkcje dostają połączenie `conn` z tabelą zamówień sklepu internetowego:

```sql
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer TEXT NOT NULL,
    category TEXT NOT NULL,
    amount REAL NOT NULL,      -- kwota zamówienia w zł
    -- 'paid' (opłacone) albo 'cancelled' (anulowane)
    status TEXT NOT NULL
)
```

We wszystkich funkcjach liczą się **tylko opłacone zamówienia** (`status = 'paid'`) — klient, który
ma wyłącznie anulowane zamówienia, nie pojawia się w żadnym wyniku. Kwoty (sumy i średnie)
zaokrąglij do 2 miejsc po przecinku.

1. **`sales_summary(conn)`** — słownik z czterema kluczami: `"orders"` (liczba opłaconych zamówień),
   `"revenue"` (ich łączna kwota), `"average"` (średnia kwota) i `"largest"` (największa kwota).
   Gdy nie ma żadnego opłaconego zamówienia (pusta tabela albo same anulowane), zwróć
   `{"orders": 0, "revenue": 0.0, "average": None, "largest": None}`.
2. **`revenue_by_category(conn)`** — lista krotek `(kategoria, liczba_zamówień, przychód)`, od największego
   przychodu; przy remisie — alfabetycznie po kategorii. Pusta tabela → `[]`.
3. **`top_customers(conn, n)`** — lista krotek `(klient, suma_wydatków)` dla `n` klientów, którzy wydali
   najwięcej, od największej sumy; przy remisie — alfabetycznie po kliencie.
   Przykład: `top_customers(conn, 1)` → `[("Bartek", 924.99)]`; `n = 0` → `[]`.
   `n` niebędące `int` (także `bool`) → `TypeError`, ujemne → `ValueError`.
4. **`frequent_customers(conn, min_orders)`** — lista krotek `(klient, liczba_zamówień)` klientów,
   którzy mają **co najmniej** `min_orders` opłaconych zamówień, od największej liczby zamówień;
   przy remisie — alfabetycznie. Przykład: `frequent_customers(conn, 3)` → `[("Anna", 3), ("Celina", 3)]`.
   `min_orders` niebędące `int` (także `bool`) → `TypeError`, mniejsze niż 1 → `ValueError`.

Każda funkcja to jedno zapytanie SQL — liczenie w Pythonie pętlą nie jest tu potrzebne.
