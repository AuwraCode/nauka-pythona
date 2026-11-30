import sqlite3

import pytest

from solution import frequent_customers, revenue_by_category, sales_summary, top_customers

ORDERS = [
    # (customer, category, amount, status)
    ("Anna", "książki", 120.00, "paid"),
    ("Bartek", "elektronika", 899.99, "paid"),
    ("Celina", "ogród", 230.00, "paid"),
    ("Anna", "elektronika", 349.00, "paid"),
    ("Bartek", "książki", 45.50, "cancelled"),
    ("Dawid", "elektronika", 1299.00, "cancelled"),
    ("Anna", "książki", 35.90, "paid"),
    ("Filip", "elektronika", 488.00, "paid"),
    ("Celina", "książki", 59.00, "paid"),
    ("Ewa", "ogród", 89.99, "paid"),
    ("Bartek", "ogród", 25.00, "paid"),
    ("Celina", "elektronika", 199.00, "paid"),
    ("Ewa", "książki", 42.10, "paid"),
]

SCHEMA = """
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer TEXT NOT NULL,
    category TEXT NOT NULL,
    amount REAL NOT NULL,
    status TEXT NOT NULL
)
"""
INSERT = "INSERT INTO orders (customer, category, amount, status) VALUES (?, ?, ?, ?)"


def make_db(rows):
    connection = sqlite3.connect(":memory:")
    connection.execute(SCHEMA)
    connection.executemany(INSERT, rows)
    connection.commit()
    return connection


@pytest.fixture
def conn():
    connection = make_db(ORDERS)
    yield connection
    connection.close()


@pytest.fixture
def empty_conn():
    connection = make_db([])
    yield connection
    connection.close()


@pytest.fixture
def cancelled_only_conn():
    connection = make_db([("Dawid", "elektronika", 1299.00, "cancelled"), ("Ewa", "ogród", 15.00, "cancelled")])
    yield connection
    connection.close()


def test_sales_summary(conn):
    result = sales_summary(conn)
    expected = {"orders": 11, "revenue": 2537.98, "average": 230.73, "largest": 899.99}
    assert result == pytest.approx(expected), f"sales_summary(conn) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("fixture_name", ["empty_conn", "cancelled_only_conn"])
def test_sales_summary_without_paid_orders(request, fixture_name):
    # Pusta tabela i tabela z samymi anulowanymi zamówieniami: SUM, AVG i MAX nie mają czego liczyć.
    connection = request.getfixturevalue(fixture_name)
    result = sales_summary(connection)
    expected = {"orders": 0, "revenue": 0.0, "average": None, "largest": None}
    assert result == expected, f"sales_summary(conn) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_revenue_by_category(conn):
    result = revenue_by_category(conn)
    expected = [("elektronika", 4, 1935.99), ("ogród", 3, 344.99), ("książki", 4, 257.0)]
    assert result == expected, f"revenue_by_category(conn) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_revenue_by_category_ties_sorted_by_name():
    # Dwie kategorie z tym samym przychodem — o kolejności decyduje nazwa kategorii.
    connection = make_db(
        [
            ("Anna", "zabawki", 50.0, "paid"),
            ("Ewa", "kuchnia", 30.0, "paid"),
            ("Ewa", "kuchnia", 20.0, "paid"),
            ("Bartek", "auto", 10.0, "paid"),
        ]
    )
    try:
        result = revenue_by_category(connection)
    finally:
        connection.close()
    expected = [("kuchnia", 2, 50.0), ("zabawki", 1, 50.0), ("auto", 1, 10.0)]
    assert result == expected, f"revenue_by_category(conn) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_revenue_by_category_empty_table(empty_conn):
    result = revenue_by_category(empty_conn)
    assert result == [], f"revenue_by_category(conn) powinno zwrócić [], a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("n", "expected"),
    [
        (0, []),
        (1, [("Bartek", 924.99)]),
        (3, [("Bartek", 924.99), ("Anna", 504.9), ("Celina", 488.0)]),
        (4, [("Bartek", 924.99), ("Anna", 504.9), ("Celina", 488.0), ("Filip", 488.0)]),  # remis: alfabetycznie
        (10, [("Bartek", 924.99), ("Anna", 504.9), ("Celina", 488.0), ("Filip", 488.0), ("Ewa", 132.09)]),
    ],
)
def test_top_customers(conn, n, expected):
    # Dawid ma tylko anulowane zamówienie, więc nie pojawia się nigdy.
    result = top_customers(conn, n)
    assert result == expected, f"top_customers(conn, {n}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_top_customers_empty_table(empty_conn):
    result = top_customers(empty_conn, 3)
    assert result == [], f"top_customers(conn, 3) powinno zwrócić [], a zwróciło {result!r}"


@pytest.mark.parametrize("n", ["3", 2.5, None, True])
def test_top_customers_rejects_non_int(conn, n):
    with pytest.raises(TypeError):
        top_customers(conn, n)


def test_top_customers_rejects_negative(conn):
    with pytest.raises(ValueError):
        top_customers(conn, -1)


@pytest.mark.parametrize(
    ("min_orders", "expected"),
    [
        (1, [("Anna", 3), ("Celina", 3), ("Bartek", 2), ("Ewa", 2), ("Filip", 1)]),
        (2, [("Anna", 3), ("Celina", 3), ("Bartek", 2), ("Ewa", 2)]),  # anulowane się nie liczą
        (3, [("Anna", 3), ("Celina", 3)]),
        (4, []),
    ],
)
def test_frequent_customers(conn, min_orders, expected):
    result = frequent_customers(conn, min_orders)
    assert result == expected, (
        f"frequent_customers(conn, {min_orders}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_frequent_customers_empty_table(empty_conn):
    result = frequent_customers(empty_conn, 1)
    assert result == [], f"frequent_customers(conn, 1) powinno zwrócić [], a zwróciło {result!r}"


@pytest.mark.parametrize("min_orders", ["2", 1.5, None, False])
def test_frequent_customers_rejects_non_int(conn, min_orders):
    with pytest.raises(TypeError):
        frequent_customers(conn, min_orders)


@pytest.mark.parametrize("min_orders", [0, -3])
def test_frequent_customers_rejects_less_than_one(conn, min_orders):
    with pytest.raises(ValueError):
        frequent_customers(conn, min_orders)
