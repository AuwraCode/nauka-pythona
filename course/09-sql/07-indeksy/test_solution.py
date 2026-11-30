import sqlite3
from datetime import datetime, timedelta

import pytest

from solution import create_indexes, orders_in_month, query_plan, used_indexes

SCHEMA = """
CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    email TEXT NOT NULL,
    city TEXT NOT NULL
);
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    status TEXT NOT NULL,
    created_at TEXT NOT NULL,
    total INTEGER NOT NULL
);
"""

# Indeksy, które ma utworzyć create_indexes — testy pozostałych funkcji tworzą je same.
INDEXES = """
CREATE INDEX idx_orders_customer ON orders (customer_id);
CREATE INDEX idx_orders_status_created ON orders (status, created_at);
CREATE UNIQUE INDEX idx_customers_email ON customers (email);
"""

STATUSES = ("new", "paid", "shipped", "cancelled")
CITIES = ("Kraków", "Gdańsk", "Poznań", "Wrocław", "Łódź")
FIRST = datetime(2023, 11, 1, 8, 0)

CUSTOMERS = [(i, f"klient{i}@example.com", CITIES[i % 5]) for i in range(1, 51)]
ORDERS = [
    # (id, customer_id, status, created_at, total) — co 17 godzin, od listopada 2023 do grudnia 2024
    (i, (i * 7) % 50 + 1, STATUSES[(i * 3) % 4], (FIRST + timedelta(hours=17 * i)).strftime("%Y-%m-%d %H:%M:%S"), 1000 + (i * 37) % 9000)
    for i in range(1, 601)
] + [
    (601, 5, "paid", "2024-03-01 00:00:00", 4200),  # pierwsza sekunda marca — należy do marca
    (602, 6, "paid", "2024-04-01 00:00:00", 4300),  # pierwsza sekunda kwietnia — już nie
    (603, 7, "paid", "2024-02-29 23:59:59", 4400),  # ostatnia sekunda lutego — też nie
]
ORDER_ROWS = {order[0]: (order[0], order[3], order[4]) for order in ORDERS}

# Fragment planu, który pokazuje, że indeks (status, created_at) zawęża także zakres dat.
DATE_RANGE_MARK = "idx_orders_status_created (status=? AND created_at"


def make_db(with_indexes):
    connection = sqlite3.connect(":memory:")
    connection.executescript(SCHEMA)
    connection.executemany("INSERT INTO customers VALUES (?, ?, ?)", CUSTOMERS)
    connection.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", ORDERS)
    if with_indexes:
        connection.executescript(INDEXES)
    connection.commit()
    return connection


@pytest.fixture
def conn():
    connection = make_db(with_indexes=False)
    yield connection
    connection.close()


@pytest.fixture
def indexed_conn():
    connection = make_db(with_indexes=True)
    yield connection
    connection.close()


def plan_of(connection, sql, params=()):
    """Plan liczony bez udziału rozwiązania — punkt odniesienia dla testów."""
    return [row[3] for row in connection.execute("EXPLAIN QUERY PLAN " + sql, params)]


def index_columns(connection, name):
    return [row[2] for row in connection.execute(f"PRAGMA index_info({name})")]


def index_names(connection):
    rows = connection.execute("SELECT name FROM sqlite_master WHERE type = 'index' ORDER BY name").fetchall()
    return [row[0] for row in rows]


def uses_date_range(details):
    return any(DATE_RANGE_MARK in detail for detail in details)


def rows(*ids):
    return [ORDER_ROWS[order_id] for order_id in ids]


# --- query_plan ------------------------------------------------------------------------------

PLAN_QUERIES = [
    ("SELECT * FROM orders WHERE customer_id = ?", (7,)),
    ("SELECT id FROM customers WHERE email = ?", ("klient7@example.com",)),
    ("SELECT * FROM orders WHERE status = ? ORDER BY created_at", ("paid",)),
    ("SELECT c.email, o.total FROM customers AS c JOIN orders AS o ON o.customer_id = c.id WHERE c.city = ?", ("Kraków",)),
    ("SELECT * FROM orders ORDER BY total", ()),
]


@pytest.mark.parametrize("fixture_name", ["conn", "indexed_conn"])
@pytest.mark.parametrize(("sql", "params"), PLAN_QUERIES)
def test_query_plan(request, fixture_name, sql, params):
    connection = request.getfixturevalue(fixture_name)
    expected = plan_of(connection, sql, params)
    result = query_plan(connection, sql, params)
    assert result == expected, f"query_plan(conn, {sql!r}, {params!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_query_plan_default_params(conn):
    result = query_plan(conn, "SELECT * FROM orders")
    expected = plan_of(conn, "SELECT * FROM orders")
    assert result == expected, f"query_plan(conn, 'SELECT * FROM orders') powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_query_plan_does_not_run_the_query(conn):
    query_plan(conn, "DELETE FROM orders WHERE status = ?", ("new",))
    result = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    assert result == 603, f"liczba zamówień po query_plan(conn, 'DELETE ...') powinno zwrócić 603, a zwróciło {result!r}"


@pytest.mark.parametrize("sql", [None, 42, ["SELECT 1"]])
def test_query_plan_rejects_non_text(conn, sql):
    with pytest.raises(TypeError):
        query_plan(conn, sql)


# --- used_indexes ----------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("sql", "params", "expected"),
    [
        ("SELECT * FROM orders WHERE customer_id = ?", (7,), ["idx_orders_customer"]),
        ("SELECT id FROM customers WHERE email = ?", ("klient7@example.com",), ["idx_customers_email"]),  # COVERING
        ("SELECT * FROM orders WHERE status = ? ORDER BY created_at", ("paid",), ["idx_orders_status_created"]),
        (
            "SELECT * FROM orders WHERE customer_id = ? OR status = ?",  # MULTI-INDEX OR: dwa indeksy naraz
            (7, "paid"),
            ["idx_orders_customer", "idx_orders_status_created"],
        ),
        (
            "SELECT c.email, o.total FROM customers AS c JOIN orders AS o ON o.customer_id = c.id WHERE c.city = ?",
            ("Kraków",),
            ["idx_orders_customer"],
        ),
        ("SELECT * FROM orders WHERE id = ?", (7,), []),  # klucz główny to nie nazwany indeks
        ("SELECT * FROM orders WHERE total > ?", (5000,), []),  # SCAN
        ("SELECT * FROM customers AS a JOIN customers AS b ON a.city = b.city", (), []),  # indeks tymczasowy (AUTOMATIC)
    ],
)
def test_used_indexes(indexed_conn, sql, params, expected):
    result = used_indexes(indexed_conn, sql, params)
    assert result == expected, f"used_indexes(conn, {sql!r}, {params!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_used_indexes_without_indexes(conn):
    result = used_indexes(conn, "SELECT * FROM orders WHERE customer_id = ?", (7,))
    assert result == [], f"used_indexes(conn, 'SELECT * FROM orders WHERE customer_id = ?', (7,)) powinno zwrócić [], a zwróciło {result!r}"


@pytest.mark.parametrize("sql", [None, 42])
def test_used_indexes_rejects_non_text(indexed_conn, sql):
    with pytest.raises(TypeError):
        used_indexes(indexed_conn, sql)


# --- create_indexes --------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("idx_orders_customer", ["customer_id"]),
        ("idx_orders_status_created", ["status", "created_at"]),  # kolejność kolumn ma znaczenie
        ("idx_customers_email", ["email"]),
    ],
)
def test_create_indexes_columns(conn, name, expected):
    create_indexes(conn)
    result = index_columns(conn, name)
    assert result == expected, f"index_columns(conn, {name!r}) po create_indexes(conn) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_create_indexes_email_is_unique(conn):
    create_indexes(conn)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO customers (email, city) VALUES ('klient1@example.com', 'Opole')")


def test_create_indexes_twice(conn):
    create_indexes(conn)
    create_indexes(conn)  # drugie wywołanie nie może zgłosić błędu
    result = index_names(conn)
    expected = ["idx_customers_email", "idx_orders_customer", "idx_orders_status_created"]
    assert result == expected, f"index_names(conn) po dwóch create_indexes(conn) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_create_indexes_speeds_up_lookup(conn):
    create_indexes(conn)
    details = plan_of(conn, "SELECT * FROM orders WHERE status = ? AND created_at >= ?", ("paid", "2024-03-01"))
    result = uses_date_range(details)
    assert result is True, f"uses_date_range({details!r}) po create_indexes(conn) powinno zwrócić True, a zwróciło {result!r}"


# --- orders_in_month -------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("status", "year", "month", "expected"),
    [
        # 601 (1 marca, 00:00:00) jest pierwsze; 602 (1 kwietnia) i 603 (29 lutego) nie należą do marca
        ("paid", 2024, 3, rows(601, 171, 175, 179, 183, 187, 191, 195, 199, 203, 207, 211)),
        ("shipped", 2023, 12, rows(42, 46, 50, 54, 58, 62, 66, 70, 74, 78, 82)),  # grudzień -> koniec: 2024-01-01
        ("cancelled", 2024, 12, rows(561, 565, 569, 573, 577, 581, 585, 589, 593, 597)),
        ("new", 2024, 2, rows(132, 136, 140, 144, 148, 152, 156, 160, 164, 168)),
        ("paid", 2025, 1, []),  # poza zakresem danych
        ("refunded", 2024, 3, []),  # nie ma takiego statusu
    ],
)
def test_orders_in_month(indexed_conn, status, year, month, expected):
    result = orders_in_month(indexed_conn, status, year, month)
    assert result == expected, (
        f"orders_in_month(conn, {status!r}, {year}, {month}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_orders_in_month_without_indexes(conn):
    # Indeks przyspiesza zapytanie, ale nie zmienia wyniku.
    result = orders_in_month(conn, "new", 2024, 2)
    expected = rows(132, 136, 140, 144, 148, 152, 156, 160, 164, 168)
    assert result == expected, f"orders_in_month(conn, 'new', 2024, 2) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(("status", "year", "month"), [("paid", 2024, 3), ("shipped", 2023, 12)])
def test_orders_in_month_uses_index_for_dates(indexed_conn, status, year, month):
    executed = []
    indexed_conn.set_trace_callback(executed.append)  # zapisuje każde wykonane polecenie SQL
    try:
        orders_in_month(indexed_conn, status, year, month)
    finally:
        indexed_conn.set_trace_callback(None)
    selects = [sql for sql in executed if sql.lstrip().upper().startswith("SELECT")]
    details = [detail for sql in selects for detail in plan_of(indexed_conn, sql)]
    result = bool(selects) and all(uses_date_range(plan_of(indexed_conn, sql)) for sql in selects)
    assert result is True, (
        f"uses_date_range({details!r}) dla orders_in_month(conn, {status!r}, {year}, {month}) "
        f"powinno zwrócić True, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("status", "year", "month"),
    [(None, 2024, 3), (5, 2024, 3), ("paid", "2024", 3), ("paid", 2024.0, 3), ("paid", True, 3), ("paid", 2024, "3"), ("paid", 2024, None)],
)
def test_orders_in_month_rejects_wrong_types(indexed_conn, status, year, month):
    with pytest.raises(TypeError):
        orders_in_month(indexed_conn, status, year, month)


@pytest.mark.parametrize("month", [0, 13, -1])
def test_orders_in_month_rejects_bad_month(indexed_conn, month):
    with pytest.raises(ValueError):
        orders_in_month(indexed_conn, "paid", 2024, month)
