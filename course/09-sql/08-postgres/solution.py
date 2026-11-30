# Rozwiązanie wzorcowe — PostgreSQL: przenośne funkcje dostępu do danych.
from contextlib import closing

PARAMSTYLES = ("qmark", "format")  # qmark: sqlite3 (?), format: psycopg (%s)


def adapt_query(sql, paramstyle):
    """Zamienia zapytanie z placeholderami ? na styl paramstyle."""
    if not isinstance(sql, str):
        raise TypeError(f"sql musi być napisem, a jest typu {type(sql).__name__}")
    if paramstyle not in PARAMSTYLES:
        raise ValueError(f"nieznany paramstyle {paramstyle!r}; dozwolone: {', '.join(PARAMSTYLES)}")
    if paramstyle == "qmark":
        return sql
    result = []
    in_literal = False  # czy jesteśmy wewnątrz napisu '...'
    for char in sql:
        if char == "'":
            # '' wewnątrz napisu przełącza stan dwa razy, więc zostajemy w napisie — tak ma być.
            in_literal = not in_literal
            result.append(char)
        elif char == "%":
            result.append("%%")  # psycopg traktuje % specjalnie w CAŁYM zapytaniu, także w napisach
        elif char == "?" and not in_literal:
            result.append("%s")
        else:
            result.append(char)
    return "".join(result)


def _check_priority(priority):
    if isinstance(priority, bool) or not isinstance(priority, int):
        raise TypeError(f"priority musi być typu int, a jest typu {type(priority).__name__}")
    if priority not in (1, 2, 3):
        raise ValueError("priority musi być równe 1, 2 albo 3")


def add_task(conn, paramstyle, title, priority=2):
    """Dodaje zadanie i zwraca jego id (z RETURNING — działa w SQLite i PostgreSQL)."""
    if not isinstance(title, str):
        raise TypeError(f"title musi być napisem, a jest typu {type(title).__name__}")
    title = title.strip()
    if not title:
        raise ValueError("title nie może być pusty")
    _check_priority(priority)
    sql = adapt_query("INSERT INTO tasks (title, priority) VALUES (?, ?) RETURNING id", paramstyle)
    # Tylko metody z DB-API: cursor(), execute(), fetchone(), close(), commit().
    # closing() zamyka kursor także w sqlite3, którego kursor nie jest menedżerem kontekstu.
    with closing(conn.cursor()) as cursor:
        cursor.execute(sql, (title, priority))  # wynik execute() jest nieokreślony — nie łańcuchujemy
        (task_id,) = cursor.fetchone()
    conn.commit()
    return task_id


def get_or_create_tag(conn, paramstyle, name):
    """Zwraca id tagu o danej nazwie; jeśli go nie ma — najpierw go tworzy."""
    if not isinstance(name, str):
        raise TypeError(f"name musi być napisem, a jest typu {type(name).__name__}")
    name = name.strip().lower()
    if not name:
        raise ValueError("name nie może być pusty")
    # DO NOTHING nie zwróciłoby wiersza przy konflikcie — „pusty” UPDATE sprawia, że RETURNING
    # oddaje id zarówno nowego, jak i istniejącego tagu. Składnia jest ta sama w obu bazach.
    sql = adapt_query(
        """
        INSERT INTO tags (name) VALUES (?)
        ON CONFLICT (name) DO UPDATE SET name = excluded.name
        RETURNING id
        """,
        paramstyle,
    )
    with closing(conn.cursor()) as cursor:
        cursor.execute(sql, (name,))
        (tag_id,) = cursor.fetchone()
    conn.commit()
    return tag_id


def open_tasks(conn, paramstyle, max_priority=3):
    """Zwraca (id, tytuł, priorytet) niezrobionych zadań o priorytecie najwyżej max_priority."""
    _check_priority(max_priority)
    sql = adapt_query(
        """
        SELECT id, title, priority
        FROM tasks
        WHERE done = ? AND priority <= ?
        ORDER BY priority, id
        """,
        paramstyle,
    )
    with closing(conn.cursor()) as cursor:
        cursor.execute(sql, (False, max_priority))  # bool: w SQLite to 0, w PostgreSQL — false
        return [tuple(row) for row in cursor.fetchall()]
