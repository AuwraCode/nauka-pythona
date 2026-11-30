# Rozwiązanie wzorcowe — indeksy i EXPLAIN QUERY PLAN.
import re

# "USING INDEX nazwa" albo "USING COVERING INDEX nazwa". Indeksy tymczasowe
# ("USING AUTOMATIC COVERING INDEX (kolumna=?)") nie mają nazwy, więc ten wzorzec ich nie złapie.
INDEX_NAME = re.compile(r"USING (?:COVERING )?INDEX (\w+)")


def query_plan(conn, sql, params=()):
    """Zwraca listę opisów z planu zapytania (kolumna detail z EXPLAIN QUERY PLAN)."""
    if not isinstance(sql, str):
        raise TypeError(f"sql musi być napisem, a jest typu {type(sql).__name__}")
    # EXPLAIN QUERY PLAN tylko planuje — samo zapytanie się nie wykonuje.
    rows = conn.execute("EXPLAIN QUERY PLAN " + sql, params).fetchall()
    return [row[3] for row in rows]  # wiersz planu: (id, parent, notused, detail)


def used_indexes(conn, sql, params=()):
    """Zwraca posortowaną listę nazw indeksów, których używa plan zapytania."""
    names = set()
    for detail in query_plan(conn, sql, params):
        names.update(INDEX_NAME.findall(detail))
    return sorted(names)


def create_indexes(conn):
    """Tworzy indeksy potrzebne sklepowi; drugie wywołanie niczego nie psuje."""
    conn.execute("CREATE INDEX IF NOT EXISTS idx_orders_customer ON orders (customer_id)")
    # Kolejność kolumn ma znaczenie: najpierw ta z warunkiem równości, potem ta z zakresem.
    conn.execute("CREATE INDEX IF NOT EXISTS idx_orders_status_created ON orders (status, created_at)")
    conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_customers_email ON customers (email)")
    conn.commit()


def _check_int(value, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} musi być typu int, a jest typu {type(value).__name__}")


def orders_in_month(conn, status, year, month):
    """Zwraca (id, created_at, total) zamówień o danym statusie z danego miesiąca."""
    if not isinstance(status, str):
        raise TypeError(f"status musi być napisem, a jest typu {type(status).__name__}")
    _check_int(year, "year")
    _check_int(month, "month")
    if not 1 <= month <= 12:
        raise ValueError("month musi być od 1 do 12")
    start = f"{year:04d}-{month:02d}-01"
    # Pierwszy dzień NASTĘPNEGO miesiąca — po grudniu przychodzi styczeń kolejnego roku.
    end = f"{year + 1:04d}-01-01" if month == 12 else f"{year:04d}-{month + 1:02d}-01"
    # Zakres na „gołej” kolumnie (bez strftime/substr) pozwala użyć indeksu (status, created_at).
    return conn.execute(
        """
        SELECT id, created_at, total
        FROM orders
        WHERE status = ? AND created_at >= ? AND created_at < ?
        ORDER BY created_at, id
        """,
        (status, start, end),
    ).fetchall()
