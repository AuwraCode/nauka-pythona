# Agregacje i GROUP BY — uzupełnij funkcje oznaczone TODO.
# Każda funkcja dostaje połączenie conn z tabelą orders (schemat w treści zadania).
# Liczą się tylko opłacone zamówienia (status = 'paid').


def sales_summary(conn):
    """Zwraca słownik {"orders", "revenue", "average", "largest"} dla opłaconych zamówień.

    Bez opłaconych zamówień: {"orders": 0, "revenue": 0.0, "average": None, "largest": None}.
    Kwoty zaokrąglone do 2 miejsc po przecinku.
    """
    # TODO: COUNT, SUM, AVG, MAX w jednym zapytaniu
    pass


def revenue_by_category(conn):
    """Zwraca listę krotek (kategoria, liczba zamówień, przychód).

    Od największego przychodu; przy remisie — alfabetycznie po kategorii.
    """
    # TODO: GROUP BY
    pass


def top_customers(conn, n):
    """Zwraca listę krotek (klient, suma wydatków) n klientów, którzy wydali najwięcej.

    Przy remisie — alfabetycznie. TypeError dla n innego niż int (bool też), ValueError dla ujemnego.
    """
    # TODO
    pass


def frequent_customers(conn, min_orders):
    """Zwraca listę krotek (klient, liczba zamówień) klientów z co najmniej min_orders zamówieniami.

    Od największej liczby zamówień; przy remisie — alfabetycznie.
    TypeError dla min_orders innego niż int (bool też), ValueError dla min_orders < 1.
    """
    # TODO: HAVING
    pass
