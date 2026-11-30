# Indeksy i EXPLAIN QUERY PLAN — uzupełnij funkcje oznaczone TODO.
# Funkcje dostają połączenie conn z tabelami customers i orders (schemat w treści zadania).


def query_plan(conn, sql, params=()):
    """Zwraca listę opisów planu zapytania sql (kolumna detail z EXPLAIN QUERY PLAN).

    Samo zapytanie nie może się wykonać. TypeError, jeśli sql nie jest napisem.
    """
    # TODO
    pass


def used_indexes(conn, sql, params=()):
    """Zwraca posortowaną listę nazw indeksów, z których korzysta plan zapytania.

    Bez powtórzeń; indeksy tymczasowe (AUTOMATIC) i klucz główny się nie liczą.
    TypeError, jeśli sql nie jest napisem.
    """
    # TODO: wykorzystaj query_plan
    pass


def create_indexes(conn):
    """Tworzy indeksy idx_orders_customer, idx_orders_status_created i idx_customers_email.

    Drugie wywołanie nie może zgłosić błędu.
    """
    # TODO
    pass


def orders_in_month(conn, status, year, month):
    """Zwraca listę krotek (id, created_at, total) zamówień o statusie status z danego miesiąca.

    Od najstarszego; przy tej samej chwili — po id. Zapytanie ma korzystać z indeksu
    idx_orders_status_created także dla dat. TypeError dla złych typów, ValueError dla month spoza 1–12.
    """
    # TODO: zakres dat zamiast funkcji na kolumnie
    pass
