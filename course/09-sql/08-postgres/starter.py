# PostgreSQL: przenośne funkcje dostępu do danych — uzupełnij funkcje oznaczone TODO.
# Funkcje 2–4 dostają połączenie DB-API (sqlite3 albo „psycopg”) i paramstyle: "qmark" albo "format".
# Używaj tylko conn.cursor(), cursor.execute(), cursor.fetchone()/fetchall(), cursor.close() i conn.commit().
from contextlib import closing


def adapt_query(sql, paramstyle):
    """Zamienia zapytanie z placeholderami ? na styl paramstyle.

    "qmark" -> bez zmian. "format" -> każde ? poza napisem '...' zamienia na %s,
    a każdy znak % (także w napisach) na %%.
    TypeError, gdy sql nie jest napisem; ValueError dla innego paramstyle.
    """
    # TODO: pętla po znakach z flagą „jestem w napisie”
    pass


def add_task(conn, paramstyle, title, priority=2):
    """Dodaje zadanie (tytuł bez spacji na brzegach) i zwraca jego id z RETURNING.

    TypeError dla złych typów, ValueError dla pustego tytułu, priority spoza 1–3
    albo nieznanego paramstyle.
    """
    # TODO
    pass


def get_or_create_tag(conn, paramstyle, name):
    """Zwraca id tagu o nazwie name (bez spacji na brzegach, małymi literami); brakujący tworzy.

    TypeError, gdy name nie jest napisem; ValueError dla pustej nazwy.
    """
    # TODO: INSERT ... ON CONFLICT ... RETURNING id
    pass


def open_tasks(conn, paramstyle, max_priority=3):
    """Zwraca listę krotek (id, tytuł, priorytet) niezrobionych zadań o priorytecie <= max_priority.

    Posortowane po priorytecie, potem po id. TypeError, gdy max_priority nie jest int
    (bool się nie liczy); ValueError dla wartości spoza 1–3.
    """
    # TODO
    pass
