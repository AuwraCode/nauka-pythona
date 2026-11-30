# Transakcje: commit i rollback

Przelew to dwie zmiany: odjęcie pieniędzy z jednego konta i dodanie ich na drugie. Co, jeśli
pierwsza się uda, a druga nie — bo program się wysypie, zabraknie prądu albo drugie konto nie
istnieje? Pieniądze znikną. **Transakcja** łączy kilka zmian w całość: wykonują się wszystkie
albo żadna.

W przykładach używamy portfeli z saldem w **groszach** — pieniądze trzyma się jako liczby całkowite,
bo `0.1 + 0.2` to w Pythonie `0.30000000000000004`:

```python
import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript("""
    CREATE TABLE wallets (
        id INTEGER PRIMARY KEY,
        owner TEXT NOT NULL,
        balance INTEGER NOT NULL CHECK (balance >= 0)   -- w groszach
    );
    INSERT INTO wallets (id, owner, balance) VALUES
        (1, 'Ala', 5000), (2, 'Olek', 1000);
""")

def show():
    return conn.execute(
        "SELECT id, balance FROM wallets ORDER BY id"
    ).fetchall()
```

## BEGIN, COMMIT, ROLLBACK

W SQL transakcję otwiera `BEGIN`, a kończy jedno z dwóch poleceń:

- **`COMMIT`** — zatwierdza wszystkie zmiany od `BEGIN`; od teraz są trwałe i widzą je inni,
- **`ROLLBACK`** — cofa wszystkie zmiany od `BEGIN`, jakby ich nie było.

Moduł `sqlite3` (w domyślnym trybie) **sam** wysyła `BEGIN` przed pierwszym `INSERT`, `UPDATE`,
`DELETE` albo `REPLACE`. Nie robi tego przed `SELECT` ani `CREATE TABLE`. Czy transakcja jest
otwarta, sprawdzisz w `conn.in_transaction`. Zamknięcie transakcji należy do Ciebie:

```python
show(), conn.in_transaction
# ([(1, 5000), (2, 1000)], False)

conn.execute("UPDATE wallets SET balance = balance - 2000 WHERE id = 1")
show(), conn.in_transaction
# ([(1, 3000), (2, 1000)], True) — sqlite3 otworzył transakcję

conn.rollback()
show(), conn.in_transaction
# ([(1, 5000), (2, 1000)], False) — zmiana cofnięta

conn.execute("UPDATE wallets SET balance = balance - 2000 WHERE id = 1")
conn.execute("UPDATE wallets SET balance = balance + 2000 WHERE id = 2")
conn.commit()
show(), conn.in_transaction
# ([(1, 3000), (2, 3000)], False) — oba kroki zatwierdzone
```

Transakcja otwiera się nawet wtedy, gdy `UPDATE` nie trafi w żaden wiersz
(`rowcount == 0`, a `in_transaction` to `True`) — ją też trzeba zamknąć.

## Co widzi inne połączenie

Niezatwierdzone zmiany widzi **tylko** połączenie, które je zrobiło. Sprawdź to na dwóch
połączeniach do jednego pliku:

```python
import os
import tempfile

with tempfile.TemporaryDirectory() as folder:
    path = os.path.join(folder, "bank.db")
    first = sqlite3.connect(path)
    # czekaj na blokadę najwyżej 0,5 s
    second = sqlite3.connect(path, timeout=0.5)
    first.execute(
        "CREATE TABLE wallets (id INTEGER PRIMARY KEY, "
        "balance INTEGER NOT NULL)"
    )
    first.execute("INSERT INTO wallets VALUES (1, 5000)")
    first.commit()

    # bez commit
    first.execute("UPDATE wallets SET balance = 0 WHERE id = 1")
    first.execute("SELECT balance FROM wallets").fetchone()
    # (0,)
    second.execute("SELECT balance FROM wallets").fetchone()
    # (5000,) — stara wartość
    second.execute("UPDATE wallets SET balance = 1 WHERE id = 1")
    # OperationalError: database is locked — SQLite pozwala zapisywać
    # jednemu połączeniu naraz

    second.rollback()
    first.commit()
    second.execute("SELECT balance FROM wallets").fetchone()
    # (0,) — po commit widać zmianę
    first.close()
    second.close()
```

Wniosek: otwarta transakcja blokuje zapis innym, a niezatwierdzone zmiany giną po zamknięciu
połączenia. Funkcja, która coś zmienia, musi transakcję **zamknąć** — `commit()` albo `rollback()`.

## Błąd w środku transakcji — krok po kroku

Pojedyncza instrukcja jest niepodzielna (lekcja 04), ale transakcja to kilka instrukcji.
Gdy jedna z nich się nie uda, baza cofa **tylko ją**:

```python
conn.execute("UPDATE wallets SET balance = balance + 5000 WHERE id = 2")
# krok 1: udany
conn.execute("UPDATE wallets SET balance = balance - 5000 WHERE id = 1")
# krok 2: IntegrityError: CHECK constraint failed: balance >= 0 —
# Ala ma tylko 3000
show(), conn.in_transaction
# ([(1, 3000), (2, 8000)], True)
```

| stan | Ala | Olek | `in_transaction` |
|---|---|---|---|
| przed | 3000 | 3000 | `False` |
| po kroku 1 | 3000 | 8000 | `True` |
| po błędzie w kroku 2 | 3000 | 8000 | `True` — krok 1 nadal czeka |
| po `conn.rollback()` | 3000 | 3000 | `False` |

Po błędzie transakcja **wciąż jest otwarta**, a pierwszy krok w niej siedzi. Jeśli o tym
zapomnisz, zatwierdzi go następny `commit()` — choćby z zupełnie innej funkcji:

```python
def pay_unsafe(conn, from_id, to_id, amount):
    try:
        conn.execute(
            "UPDATE wallets SET balance = balance + ? WHERE id = ?",
            (amount, to_id)
        )
        conn.execute(
            "UPDATE wallets SET balance = balance - ? WHERE id = ?",
            (amount, from_id)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False          # błąd złapany, ale bez rollback()

pay_unsafe(conn, 2, 1, 9999)
# False — Olek nie ma 9999, ale Ala dostała już +9999
pay_unsafe(conn, 1, 2, 100)
# True — i jej commit() zatwierdza też tamte +9999
show()
# [(1, 12899), (2, 3100)] — 9999 groszy wzięło się znikąd
```

## Wzorzec: commit albo rollback

Każdą funkcję, która zmienia dane, pisz tak, żeby kończyła się **zawsze** jednym z dwóch:

```python
def pay(conn, from_id, to_id, amount):
    try:
        conn.execute(
            "UPDATE wallets SET balance = balance + ? WHERE id = ?",
            (amount, to_id)
        )
        conn.execute(
            "UPDATE wallets SET balance = balance - ? WHERE id = ?",
            (amount, from_id)
        )
        conn.commit()
    except Exception:
        # cofnij wszystko, co zdążyło się wykonać
        conn.rollback()
        # i przekaż błąd dalej — wywołujący musi się o nim dowiedzieć
        raise
```

Tu `except Exception` jest na miejscu: nie „obsługuje” błędu, tylko sprząta i puszcza go dalej.

### with conn:

To samo zrobi blok `with conn:` — po udanym bloku wywoła `commit()`, a gdy z bloku wyleci
wyjątek, wywoła `rollback()` i przepuści wyjątek dalej:

```python
def pay_with(conn, from_id, to_id, amount):
    with conn:
        conn.execute(
            "UPDATE wallets SET balance = balance + ? WHERE id = ?",
            (amount, to_id)
        )
        conn.execute(
            "UPDATE wallets SET balance = balance - ? WHERE id = ?",
            (amount, from_id)
        )

pay_with(conn, 2, 1, 9999)
# IntegrityError, a stan i in_transaction jak przed wywołaniem
pay_with(conn, 2, 1, 100)
# zatwierdzone
```

`return` wewnątrz `with conn:` też kończy blok „udanie”, więc zatwierdza zmiany. Własny wyjątek
(`raise LookupError(...)`) w środku bloku cofa transakcję tak samo jak błąd bazy. Pamiętaj:
`with conn:` **nie zamyka** połączenia — tylko zamyka transakcję.

## Kto zatwierdza? Funkcje, które się składają

Jeśli każda mała funkcja sama robi `commit()`, nie da się z nich złożyć większej, atomowej
operacji — każdy kawałek zostanie zatwierdzony osobno. Dlatego funkcje pomocnicze **nie**
zatwierdzają, a o transakcji decyduje funkcja na samej górze:

```python
conn.executescript("""
    CREATE TABLE orders (id INTEGER PRIMARY KEY,
                         customer TEXT NOT NULL);
    CREATE TABLE order_items (
        id INTEGER PRIMARY KEY,
        order_id INTEGER NOT NULL REFERENCES orders(id),
        product TEXT NOT NULL,
        quantity INTEGER NOT NULL CHECK (quantity > 0)
    );
""")

def _insert_order(conn, customer):            # bez commit
    return conn.execute(
        "INSERT INTO orders (customer) VALUES (?)", (customer,)
    ).lastrowid

def _insert_item(conn, order_id, product, quantity):   # bez commit
    conn.execute(
        "INSERT INTO order_items (order_id, product, quantity) "
        "VALUES (?, ?, ?)",
        (order_id, product, quantity),
    )

def place_order(conn, customer, items):
    # jedna transakcja na całe zamówienie
    with conn:
        order_id = _insert_order(conn, customer)
        for product, quantity in items:
            _insert_item(conn, order_id, product, quantity)
    return order_id

place_order(conn, "Ala", [("kawa", 2), ("herbata", 1)])
# 1
place_order(conn, "Olek", [("kawa", 1), ("mleko", 0)])
# IntegrityError: CHECK constraint failed: quantity > 0
conn.execute("SELECT * FROM orders").fetchall()
# [(1, 'Ala')] — po zamówieniu Olka nie ma śladu
```

Zamówienie Olka zdążyło wstawić wiersz do `orders` i pozycję z kawą, ale `rollback()` cofnął oba.

Python 3.12 dodał też parametr `autocommit` (np. `sqlite3.connect(path, autocommit=False)`),
który zmienia sposób otwierania transakcji. W tym kursie zostajemy przy trybie domyślnym —
w Pythonie 3.14 nadal jest domyślny.

## Typowe błędy

**Brak `commit()`** — zmiany widać w tym samym połączeniu, więc wszystko „działa”, dopóki
połączenie się nie zamknie albo ktoś inny nie zajrzy do bazy:

```python
# ❌ zginie po close()
conn.execute("UPDATE wallets SET balance = 0 WHERE id = ?", (1,))
# ✅
with conn:
    conn.execute("UPDATE wallets SET balance = 0 WHERE id = ?", (1,))
```

**Złapany wyjątek bez `rollback()`** — połowa operacji czeka w otwartej transakcji na cudzy `commit()`:

```python
except sqlite3.IntegrityError:
    return False                # ❌
except sqlite3.IntegrityError:
    conn.rollback()             # ✅ najpierw posprzątaj
    raise ValueError("za mało środków")
```

**`commit()` w funkcji pomocniczej** — pętla po takich funkcjach nie jest już atomowa:

```python
# ❌ błąd przy trzecim zostawia dwa pierwsze
for item in items:
    add_item_and_commit(conn, item)
# ✅ jeden commit albo jeden rollback na całość
with conn:
    for item in items:
        _add_item(conn, item)
```

**`with conn:` jako zamknięcie połączenia** — blok zamyka tylko transakcję, a połączenie zostaje
otwarte, dopóki ktoś nie wywoła `close()`:

```python
# ❌ po bloku połączenie nadal jest otwarte
with sqlite3.connect("app.db") as conn:
    ...
# ✅ closing() z contextlib zamknie je po bloku
#    a with conn: zatwierdzi albo cofnie zmiany
with closing(sqlite3.connect("app.db")) as conn:
    with conn:
        ...
```

**Pieniądze jako `float`** — `0.1 + 0.2 == 0.3` to `False`, a błędy zaokrągleń się kumulują:

```python
balance = 10.50     # ❌ float
balance = 1050      # ✅ grosze jako int
```

## Zadanie

Funkcje dostają połączenie `conn` z bazą banku (klucze obce są włączone). Kwoty i salda
to **liczby całkowite w groszach**:

```sql
CREATE TABLE accounts (
    id INTEGER PRIMARY KEY,
    owner TEXT NOT NULL,
    balance INTEGER NOT NULL CHECK (balance >= 0)
);
CREATE TABLE transfers (
    id INTEGER PRIMARY KEY,
    from_id INTEGER NOT NULL REFERENCES accounts(id),
    to_id INTEGER NOT NULL REFERENCES accounts(id),
    amount INTEGER NOT NULL CHECK (amount > 0)
);
```

Każda funkcja musi zostawić bazę w porządku: po sukcesie zmiany są **zatwierdzone** (testy
wywołują potem `conn.rollback()` i sprawdzają, czy zmiany przetrwały), a po błędzie **nic się nie
zmienia** i `conn.in_transaction` to `False`. Wyjątek zawsze leci dalej, do wywołującego.
Typy sprawdzaj, zanim dotkniesz bazy: id i kwoty muszą być typu `int` (`bool` się nie liczy) —
inaczej `TypeError`.

1. **`deposit(conn, account_id, amount)`** — wpłaca `amount` groszy na konto i zwraca **nowe saldo**.
   Przykład: `deposit(conn, 3, 1500)` → `1500` dla pustego konta. `amount <= 0` → `ValueError`,
   nieistniejące konto → `LookupError`.
2. **`transfer(conn, from_id, to_id, amount)`** — odejmuje `amount` z konta `from_id`, dodaje na
   `to_id`, dopisuje wiersz do `transfers` i zwraca jego `id`. Saldo może spaść dokładnie do zera.
   `ValueError`: za mało środków (podpowiedź: `CHECK` w tabeli), `from_id == to_id`, `amount <= 0`.
   `LookupError`: którekolwiek konto nie istnieje — także gdy konto źródłowe zostało już obciążone.
3. **`transfer_all(conn, transfers)`** — wykonuje listę przelewów `(from_id, to_id, amount)`
   **w kolejności** i jako **jedną transakcję**: kolejny przelew może korzystać z pieniędzy z poprzedniego.
   Zwraca listę `id` nowych przelewów (pusta lista → `[]`). Gdy którykolwiek przelew się nie uda
   (z tych samych powodów co w `transfer`, z tymi samymi wyjątkami), cofnij **wszystkie** — także
   te wykonane wcześniej. `transfers` niebędące listą → `TypeError`.
