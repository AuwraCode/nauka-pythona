import sqlite3

import pytest

from solution import adapt_query, add_task, get_or_create_tag, open_tasks

# Schemat w wersji dla SQLite; w PostgreSQL id byłoby GENERATED ALWAYS AS IDENTITY, a done — boolean.
SCHEMA = """
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    priority INTEGER NOT NULL CHECK (priority BETWEEN 1 AND 3),
    done BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE TABLE tags (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
"""

TASKS = [
    (1, "Kupić mleko", 2, False),
    (2, "Napisać raport", 1, False),
    (3, "Umyć auto", 3, True),
    (4, "Zapłacić rachunki", 1, True),
    (5, "Oddać książki", 3, False),
    (6, "Zadzwonić do mamy", 1, False),
]
TAGS = [(1, "dom"), (2, "praca")]


class FakePgError(Exception):
    """Błąd udawanego sterownika — odpowiednik psycopg.ProgrammingError."""


def psycopg_to_sqlite(query, params):
    """Sprawdza zapytanie tak jak psycopg (%s, %%) i tłumaczy je na styl sqlite3 (?)."""
    if params is None:
        return query, ()  # psycopg bez parametrów wysyła zapytanie bez zmian
    converted = []
    placeholders = 0
    in_literal = False
    i = 0
    while i < len(query):
        char = query[i]
        if char == "%":
            following = query[i + 1 : i + 2]
            if following == "%":
                converted.append("%")
            elif following == "s":
                converted.append("?")
                placeholders += 1
            else:
                raise FakePgError(f"only '%s' is allowed as a placeholder, got '%{following}' (literal % must be written as %%)")
            i += 2
            continue
        if char == "'":
            in_literal = not in_literal
        elif char == "?" and not in_literal:
            raise FakePgError('syntax error at or near "?" — PostgreSQL does not understand ? placeholders, use %s')
        converted.append(char)
        i += 1
    if placeholders != len(params):
        raise FakePgError(f"the query has {placeholders} placeholders but {len(params)} parameters were passed")
    return "".join(converted), tuple(params)


class FakePgCursor:
    """Kursor w stylu psycopg2: execute() zwraca None, placeholdery tylko %s."""

    def __init__(self, connection):
        self.connection = connection
        self.closed = False
        self.last_query = None
        self._cursor = connection.sqlite.cursor()

    def __repr__(self):
        return f"<niezamknięty kursor, ostatnie zapytanie: {self.last_query!r}>"

    def execute(self, query, params=None):
        if self.closed:
            raise FakePgError("cursor already closed")
        self.last_query = query
        self.connection.executed.append((query, None if params is None else tuple(params)))
        sql, values = psycopg_to_sqlite(query, params)
        self._cursor.execute(sql, values)
        return None  # DB-API nie określa, co zwraca execute() — przenośny kod nie może na tym polegać

    def fetchone(self):
        return self._cursor.fetchone()

    def fetchall(self):
        return self._cursor.fetchall()

    @property
    def rowcount(self):
        return self._cursor.rowcount

    def close(self):
        self.closed = True
        self._cursor.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc_info):
        self.close()


class FakePgConnection:
    """Połączenie udające psycopg: tylko metody z DB-API (bez skrótu conn.execute)."""

    def __init__(self, sqlite_connection):
        self.sqlite = sqlite_connection
        self.executed = []  # (zapytanie, parametry) w kolejności wykonania
        self.cursors = []
        self.commits = 0

    def cursor(self):
        cursor = FakePgCursor(self)
        self.cursors.append(cursor)
        return cursor

    def commit(self):
        self.commits += 1
        self.sqlite.commit()

    def rollback(self):
        self.sqlite.rollback()


def make_raw():
    raw = sqlite3.connect(":memory:")
    raw.executescript(SCHEMA)
    raw.executemany("INSERT INTO tasks (id, title, priority, done) VALUES (?, ?, ?, ?)", TASKS)
    raw.executemany("INSERT INTO tags (id, name) VALUES (?, ?)", TAGS)
    raw.commit()
    return raw


@pytest.fixture(params=["qmark", "format"])
def db(request):
    """(połączenie dla funkcji, paramstyle, surowe połączenie sqlite3 do sprawdzania wyników)."""
    raw = make_raw()
    connection = raw if request.param == "qmark" else FakePgConnection(raw)
    yield connection, request.param, raw
    raw.close()


@pytest.fixture
def fake():
    """Tylko udawane połączenie psycopg — do podglądania wykonanych zapytań."""
    raw = make_raw()
    yield FakePgConnection(raw), raw
    raw.close()


def all_tasks(raw):
    return raw.execute("SELECT id, title, priority, done FROM tasks ORDER BY id").fetchall()


def all_tags(raw):
    return raw.execute("SELECT id, name FROM tags ORDER BY id").fetchall()


def check_committed_and_closed(connection, raw, call):
    in_transaction = raw.in_transaction
    assert in_transaction is False, f"conn.in_transaction po {call} powinno zwrócić False, a zwróciło {in_transaction!r}"
    if isinstance(connection, FakePgConnection):
        commits = connection.commits >= 1
        assert commits is True, f"czy {call} wywołało conn.commit() — powinno zwrócić True, a zwróciło {commits!r}"
        open_cursors = [cursor for cursor in connection.cursors if not cursor.closed]
        assert open_cursors == [], f"otwarte kursory po {call} powinno zwrócić [], a zwróciło {open_cursors!r}"


# --- adapt_query -----------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("sql", "expected"),
    [
        ("SELECT * FROM tasks WHERE id = ?", "SELECT * FROM tasks WHERE id = %s"),
        ("INSERT INTO tasks (title, priority) VALUES (?, ?)", "INSERT INTO tasks (title, priority) VALUES (%s, %s)"),
        ("SELECT * FROM tasks WHERE title LIKE 'Kup%' AND priority = ?", "SELECT * FROM tasks WHERE title LIKE 'Kup%%' AND priority = %s"),
        ("SELECT 'Co?' AS question, ? AS answer", "SELECT 'Co?' AS question, %s AS answer"),  # ? w napisie zostaje
        ("SELECT 'it''s ?', ?", "SELECT 'it''s ?', %s"),  # '' to apostrof wewnątrz napisu
        ("SELECT 100 % 7", "SELECT 100 %% 7"),  # % poza napisem też trzeba podwoić
        ("SELECT 1", "SELECT 1"),
        ("", ""),
    ],
)
def test_adapt_query_format(sql, expected):
    result = adapt_query(sql, "format")
    assert result == expected, f"adapt_query({sql!r}, 'format') powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    "sql",
    ["SELECT * FROM tasks WHERE id = ?", "SELECT * FROM tasks WHERE title LIKE 'Kup%' AND priority = ?", ""],
)
def test_adapt_query_qmark_keeps_query(sql):
    result = adapt_query(sql, "qmark")
    assert result == sql, f"adapt_query({sql!r}, 'qmark') powinno zwrócić {sql!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("paramstyle", ["named", "pyformat", "FORMAT", "", None])
def test_adapt_query_rejects_unknown_paramstyle(paramstyle):
    with pytest.raises(ValueError):
        adapt_query("SELECT 1", paramstyle)


@pytest.mark.parametrize("sql", [None, 42, ["SELECT 1"]])
def test_adapt_query_rejects_non_text(sql):
    with pytest.raises(TypeError):
        adapt_query(sql, "format")


# --- add_task --------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("title", "priority", "stored"),
    [
        ("Kupić chleb", 1, (7, "Kupić chleb", 1, 0)),
        ("  Posprzątać garaż  ", 3, (7, "Posprzątać garaż", 3, 0)),  # bez spacji na brzegach
        ("Rabat 50% na 'Lalkę'", 2, (7, "Rabat 50% na 'Lalkę'", 2, 0)),  # % i apostrof w danych
        ("x'); DROP TABLE tasks; --", 2, (7, "x'); DROP TABLE tasks; --", 2, 0)),
    ],
)
def test_add_task(db, title, priority, stored):
    conn, paramstyle, raw = db
    result = add_task(conn, paramstyle, title, priority)
    assert result == 7, f"add_task(conn, {paramstyle!r}, {title!r}, {priority}) powinno zwrócić 7, a zwróciło {result!r}"
    check_committed_and_closed(conn, raw, f"add_task(conn, {paramstyle!r}, ...)")
    raw.rollback()  # zatwierdzony wiersz przetrwa rollback
    rows = all_tasks(raw)
    expected = [*TASKS, stored]
    assert rows == expected, f"all_tasks(raw) po add_task powinno zwrócić {expected!r}, a zwróciło {rows!r}"


def test_add_task_default_priority(db):
    conn, paramstyle, raw = db
    result = [add_task(conn, paramstyle, "Podlać kwiatki"), add_task(conn, paramstyle, "Wynieść śmieci")]
    assert result == [7, 8], f"dwa razy add_task(conn, {paramstyle!r}, ...) powinno zwrócić [7, 8], a zwróciło {result!r}"
    rows = all_tasks(raw)[-2:]
    expected = [(7, "Podlać kwiatki", 2, 0), (8, "Wynieść śmieci", 2, 0)]
    assert rows == expected, f"dwa ostatnie wiersze tasks powinno zwrócić {expected!r}, a zwróciło {rows!r}"


def test_add_task_passes_values_as_parameters(fake):
    conn, raw = fake
    add_task(conn, "format", "Kupić chleb", 1)
    in_text = [query for query, _ in conn.executed if "Kupić chleb" in query]
    assert in_text == [], f"zapytania z tytułem wklejonym w treść SQL powinno zwrócić [], a zwróciło {in_text!r}"
    as_params = [params for _, params in conn.executed if params and "Kupić chleb" in params]
    assert len(as_params) == 1, f"liczba wywołań execute z tytułem w parametrach powinno zwrócić 1, a zwróciło {len(as_params)}"


@pytest.mark.parametrize(("title", "priority"), [(None, 2), (42, 2), ("Zadanie", "2"), ("Zadanie", 2.0), ("Zadanie", True)])
def test_add_task_rejects_wrong_types(db, title, priority):
    conn, paramstyle, raw = db
    with pytest.raises(TypeError):
        add_task(conn, paramstyle, title, priority)
    rows = all_tasks(raw)
    assert rows == TASKS, f"all_tasks(raw) po odrzuconym add_task powinno zwrócić {TASKS!r}, a zwróciło {rows!r}"


@pytest.mark.parametrize(("title", "priority"), [("", 2), ("   ", 2), ("Zadanie", 0), ("Zadanie", 4)])
def test_add_task_rejects_bad_values(db, title, priority):
    conn, paramstyle, raw = db
    with pytest.raises(ValueError):
        add_task(conn, paramstyle, title, priority)
    rows = all_tasks(raw)
    assert rows == TASKS, f"all_tasks(raw) po odrzuconym add_task powinno zwrócić {TASKS!r}, a zwróciło {rows!r}"


def test_add_task_rejects_unknown_paramstyle(db):
    conn, _, raw = db
    with pytest.raises(ValueError):
        add_task(conn, "named", "Zadanie", 2)
    rows = all_tasks(raw)
    assert rows == TASKS, f"all_tasks(raw) po add_task(conn, 'named', ...) powinno zwrócić {TASKS!r}, a zwróciło {rows!r}"


# --- get_or_create_tag -----------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "expected_id", "expected_tags"),
    [
        ("zakupy", 3, [(1, "dom"), (2, "praca"), (3, "zakupy")]),  # nowy tag
        ("praca", 2, [(1, "dom"), (2, "praca")]),  # istniejący — bez duplikatu
        ("  PRACA ", 2, [(1, "dom"), (2, "praca")]),  # nazwa bez spacji, małymi literami
        ("Łódź", 3, [(1, "dom"), (2, "praca"), (3, "łódź")]),
    ],
)
def test_get_or_create_tag(db, name, expected_id, expected_tags):
    conn, paramstyle, raw = db
    result = get_or_create_tag(conn, paramstyle, name)
    assert result == expected_id, (
        f"get_or_create_tag(conn, {paramstyle!r}, {name!r}) powinno zwrócić {expected_id!r}, a zwróciło {result!r}"
    )
    check_committed_and_closed(conn, raw, f"get_or_create_tag(conn, {paramstyle!r}, {name!r})")
    raw.rollback()
    tags = all_tags(raw)
    assert tags == expected_tags, f"all_tags(raw) powinno zwrócić {expected_tags!r}, a zwróciło {tags!r}"


def test_get_or_create_tag_is_repeatable(db):
    conn, paramstyle, raw = db
    result = [get_or_create_tag(conn, paramstyle, name) for name in ("zakupy", "dom", "zakupy", "Zakupy", "sport")]
    expected = [3, 1, 3, 3, 4]
    assert result == expected, f"kolejne get_or_create_tag(conn, {paramstyle!r}, ...) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    tags = all_tags(raw)
    expected_tags = [(1, "dom"), (2, "praca"), (3, "zakupy"), (4, "sport")]
    assert tags == expected_tags, f"all_tags(raw) powinno zwrócić {expected_tags!r}, a zwróciło {tags!r}"


@pytest.mark.parametrize(("name", "error"), [(None, TypeError), (7, TypeError), ("", ValueError), ("  ", ValueError)])
def test_get_or_create_tag_rejects_bad_names(db, name, error):
    conn, paramstyle, raw = db
    with pytest.raises(error):
        get_or_create_tag(conn, paramstyle, name)
    tags = all_tags(raw)
    assert tags == TAGS, f"all_tags(raw) po odrzuconej nazwie powinno zwrócić {TAGS!r}, a zwróciło {tags!r}"


# --- open_tasks ------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("max_priority", "expected"),
    [
        (1, [(2, "Napisać raport", 1), (6, "Zadzwonić do mamy", 1)]),  # zadanie 4 jest już zrobione
        (2, [(2, "Napisać raport", 1), (6, "Zadzwonić do mamy", 1), (1, "Kupić mleko", 2)]),
        (3, [(2, "Napisać raport", 1), (6, "Zadzwonić do mamy", 1), (1, "Kupić mleko", 2), (5, "Oddać książki", 3)]),
    ],
)
def test_open_tasks(db, max_priority, expected):
    conn, paramstyle, raw = db
    result = open_tasks(conn, paramstyle, max_priority)
    assert result == expected, f"open_tasks(conn, {paramstyle!r}, {max_priority}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    if isinstance(conn, FakePgConnection):
        open_cursors = [cursor for cursor in conn.cursors if not cursor.closed]
        assert open_cursors == [], f"otwarte kursory po open_tasks powinno zwrócić [], a zwróciło {open_cursors!r}"


def test_open_tasks_default_priority(db):
    conn, paramstyle, raw = db
    result = open_tasks(conn, paramstyle)
    expected = [(2, "Napisać raport", 1), (6, "Zadzwonić do mamy", 1), (1, "Kupić mleko", 2), (5, "Oddać książki", 3)]
    assert result == expected, f"open_tasks(conn, {paramstyle!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_open_tasks_sees_new_task(db):
    conn, paramstyle, raw = db
    add_task(conn, paramstyle, "Pilne", 1)
    result = open_tasks(conn, paramstyle, 1)
    expected = [(2, "Napisać raport", 1), (6, "Zadzwonić do mamy", 1), (7, "Pilne", 1)]
    assert result == expected, f"open_tasks(conn, {paramstyle!r}, 1) po add_task powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(("max_priority", "error"), [("3", TypeError), (2.5, TypeError), (True, TypeError), (0, ValueError), (4, ValueError)])
def test_open_tasks_rejects_bad_priority(db, max_priority, error):
    conn, paramstyle, raw = db
    with pytest.raises(error):
        open_tasks(conn, paramstyle, max_priority)
