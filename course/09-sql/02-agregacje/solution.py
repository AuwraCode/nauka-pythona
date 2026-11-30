# Rozwiązanie wzorcowe — agregacje i GROUP BY.


def sales_summary(conn):
    """Zwraca słownik z podsumowaniem opłaconych zamówień."""
    count, revenue, average, largest = conn.execute(
        """
        SELECT COUNT(*),                          -- dla zera wierszy: 0
               ROUND(COALESCE(SUM(amount), 0), 2), -- SUM z zera wierszy to NULL, więc zamieniamy go na 0
               ROUND(AVG(amount), 2),             -- AVG z zera wierszy: NULL -> None
               MAX(amount)
        FROM orders
        WHERE status = 'paid'
        """
    ).fetchone()  # zapytanie z samymi agregatami (bez GROUP BY) zawsze zwraca dokładnie jeden wiersz
    return {"orders": count, "revenue": revenue, "average": average, "largest": largest}


def revenue_by_category(conn):
    """Zwraca (kategoria, liczba zamówień, przychód) dla opłaconych zamówień, od największego przychodu."""
    return conn.execute(
        """
        SELECT category, COUNT(*) AS orders_count, ROUND(SUM(amount), 2) AS revenue
        FROM orders
        WHERE status = 'paid'          -- filtr pojedynczych wierszy: PRZED grupowaniem
        GROUP BY category
        ORDER BY revenue DESC, category
        """
    ).fetchall()


def top_customers(conn, n):
    """Zwraca (klient, suma wydatków) n klientów, którzy wydali najwięcej."""
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"n musi być typu int, a jest typu {type(n).__name__}")
    if n < 0:
        raise ValueError("n nie może być ujemne")  # LIMIT -1 zwróciłby wszystkich
    return conn.execute(
        """
        SELECT customer, ROUND(SUM(amount), 2) AS total
        FROM orders
        WHERE status = 'paid'
        GROUP BY customer
        ORDER BY total DESC, customer
        LIMIT ?
        """,
        (n,),
    ).fetchall()


def frequent_customers(conn, min_orders):
    """Zwraca (klient, liczba opłaconych zamówień) klientów z co najmniej min_orders zamówieniami."""
    if isinstance(min_orders, bool) or not isinstance(min_orders, int):
        raise TypeError(f"min_orders musi być typu int, a jest typu {type(min_orders).__name__}")
    if min_orders < 1:
        raise ValueError("min_orders musi być co najmniej 1")
    return conn.execute(
        """
        SELECT customer, COUNT(*) AS orders_count
        FROM orders
        WHERE status = 'paid'
        GROUP BY customer
        HAVING COUNT(*) >= ?           -- filtr całych grup: PO grupowaniu
        ORDER BY orders_count DESC, customer
        """,
        (min_orders,),
    ).fetchall()
