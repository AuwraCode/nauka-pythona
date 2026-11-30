import sqlite3

import pytest

from solution import add_member, add_points, create_schema, remove_member

# Testy funkcji 2–4 korzystają z własnego schematu (takiego jak w treści zadania),
# więc nie zależą od tego, czy create_schema już działa.
SCHEMA = """
CREATE TABLE members (
    id INTEGER PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    points INTEGER NOT NULL DEFAULT 0 CHECK (points >= 0)
);
CREATE TABLE registrations (
    id INTEGER PRIMARY KEY,
    member_id INTEGER NOT NULL REFERENCES members(id) ON DELETE CASCADE,
    event TEXT NOT NULL,
    UNIQUE (member_id, event)
);
INSERT INTO members (id, email, name, points) VALUES
    (1, 'anna@example.com', 'Anna', 10),
    (2, 'bartek@example.com', 'Bartek', 0),
    (3, 'celina@example.com', 'Celina', 25);
INSERT INTO registrations (member_id, event) VALUES
    (1, 'maraton'), (1, 'półmaraton'), (2, 'maraton'), (3, 'triathlon');
"""


@pytest.fixture
def conn():
    connection = sqlite3.connect(":memory:")
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA)
    yield connection
    connection.close()


@pytest.fixture
def schema_conn():
    """Puste połączenie po wywołaniu create_schema z rozwiązania."""
    connection = sqlite3.connect(":memory:")
    create_schema(connection)
    yield connection
    connection.close()


def members(connection):
    return connection.execute("SELECT id, email, name, points FROM members ORDER BY id").fetchall()


def registrations(connection):
    return connection.execute("SELECT member_id, event FROM registrations ORDER BY id").fetchall()


def columns(connection, table):
    return [row[1] for row in connection.execute(f"PRAGMA table_info({table})")]


# --- create_schema ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("table", "expected"),
    [("members", ["id", "email", "name", "points"]), ("registrations", ["id", "member_id", "event"])],
)
def test_create_schema_creates_tables(schema_conn, table, expected):
    result = columns(schema_conn, table)
    assert result == expected, (
        f"columns(conn, {table!r}) po create_schema(conn) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_create_schema_enables_foreign_keys(schema_conn):
    result = schema_conn.execute("PRAGMA foreign_keys").fetchone()[0]
    assert result == 1, f"PRAGMA foreign_keys po create_schema(conn) powinno zwrócić 1, a zwróciło {result!r}"


def test_create_schema_points_default_to_zero(schema_conn):
    schema_conn.execute("INSERT INTO members (email, name) VALUES ('ola@example.com', 'Ola')")
    result = members(schema_conn)
    expected = [(1, "ola@example.com", "Ola", 0)]
    assert result == expected, f"members(conn) po INSERT bez points powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("sql", "params"),
    [
        ("INSERT INTO members (email, name) VALUES (?, ?)", ("anna@example.com", "Druga Anna")),  # UNIQUE
        ("INSERT INTO members (email, name) VALUES (?, ?)", (None, "Bez maila")),  # NOT NULL
        ("INSERT INTO members (email, name) VALUES (?, ?)", ("x@example.com", None)),  # NOT NULL
        ("INSERT INTO members (email, name, points) VALUES (?, ?, ?)", ("y@example.com", "Y", -1)),  # CHECK
        ("INSERT INTO members (email, name, points) VALUES (?, ?, ?)", ("z@example.com", "Z", None)),  # NOT NULL
        ("INSERT INTO registrations (member_id, event) VALUES (?, ?)", (1, "maraton")),  # UNIQUE (para)
        ("INSERT INTO registrations (member_id, event) VALUES (?, ?)", (99, "maraton")),  # FOREIGN KEY
        ("INSERT INTO registrations (member_id, event) VALUES (?, ?)", (None, "maraton")),  # NOT NULL
        ("INSERT INTO registrations (member_id, event) VALUES (?, ?)", (1, None)),  # NOT NULL
    ],
)
def test_create_schema_constraints_reject_bad_rows(schema_conn, sql, params):
    schema_conn.execute("INSERT INTO members (email, name) VALUES ('anna@example.com', 'Anna')")
    schema_conn.execute("INSERT INTO registrations (member_id, event) VALUES (1, 'maraton')")
    with pytest.raises(sqlite3.IntegrityError):
        schema_conn.execute(sql, params)


def test_create_schema_allows_same_event_for_different_members(schema_conn):
    schema_conn.execute("INSERT INTO members (email, name) VALUES ('a@example.com', 'A'), ('b@example.com', 'B')")
    schema_conn.execute("INSERT INTO registrations (member_id, event) VALUES (1, 'maraton'), (2, 'maraton')")
    schema_conn.execute("INSERT INTO registrations (member_id, event) VALUES (1, 'triathlon')")
    result = registrations(schema_conn)
    expected = [(1, "maraton"), (2, "maraton"), (1, "triathlon")]
    assert result == expected, f"registrations(conn) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_create_schema_cascade_deletes_registrations(schema_conn):
    schema_conn.execute("INSERT INTO members (email, name) VALUES ('a@example.com', 'A'), ('b@example.com', 'B')")
    schema_conn.execute("INSERT INTO registrations (member_id, event) VALUES (1, 'maraton'), (2, 'maraton')")
    schema_conn.execute("DELETE FROM members WHERE id = 1")  # bez ON DELETE CASCADE: IntegrityError
    result = registrations(schema_conn)
    expected = [(2, "maraton")]
    assert result == expected, f"registrations(conn) po usunięciu członka 1 powinno zwrócić {expected!r}, a zwróciło {result!r}"


# --- add_member ------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("email", "name", "stored"),
    [
        ("dawid@example.com", "Dawid", (4, "dawid@example.com", "Dawid", 0)),
        ("  Ewa@Example.COM ", " Ewa ", (4, "ewa@example.com", "Ewa", 0)),  # bez spacji, e-mail małymi literami
        ("o'connor@example.com", "Sean O'Connor", (4, "o'connor@example.com", "Sean O'Connor", 0)),
    ],
)
def test_add_member(conn, email, name, stored):
    result = add_member(conn, email, name)
    assert result == 4, f"add_member(conn, {email!r}, {name!r}) powinno zwrócić 4, a zwróciło {result!r}"
    row = members(conn)[-1]
    assert row == stored, f"ostatni wiersz members(conn) powinno zwrócić {stored!r}, a zwróciło {row!r}"


def test_add_member_returns_consecutive_ids(conn):
    result = [add_member(conn, "dawid@example.com", "Dawid"), add_member(conn, "ewa@example.com", "Ewa")]
    assert result == [4, 5], f"dwa wywołania add_member(conn, ...) powinno zwrócić [4, 5], a zwróciło {result!r}"


@pytest.mark.parametrize("email", ["anna@example.com", " ANNA@example.com "])
def test_add_member_rejects_duplicate_email(conn, email):
    before = members(conn)
    with pytest.raises(ValueError):
        add_member(conn, email, "Anna Druga")
    result = members(conn)
    assert result == before, f"members(conn) po odrzuconym duplikacie powinno zwrócić {before!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(("email", "name"), [(None, "Ola"), (123, "Ola"), ("ola@example.com", None)])
def test_add_member_rejects_non_text(conn, email, name):
    with pytest.raises(TypeError):
        add_member(conn, email, name)


# --- add_points ------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("member_id", "points", "expected"),
    [
        (1, 5, 15),
        (1, -10, 0),  # dokładnie zero jest dozwolone
        (3, 0, 25),
        (2, 7, 7),
    ],
)
def test_add_points(conn, member_id, points, expected):
    result = add_points(conn, member_id, points)
    assert result == expected, f"add_points(conn, {member_id}, {points}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    stored = conn.execute("SELECT points FROM members WHERE id = ?", (member_id,)).fetchone()[0]
    assert stored == expected, f"punkty członka {member_id} w bazie powinno zwrócić {expected!r}, a zwróciło {stored!r}"


def test_add_points_changes_only_one_member(conn):
    add_points(conn, 1, 5)
    result = members(conn)
    expected = [
        (1, "anna@example.com", "Anna", 15),
        (2, "bartek@example.com", "Bartek", 0),
        (3, "celina@example.com", "Celina", 25),
    ]
    assert result == expected, f"members(conn) po add_points(conn, 1, 5) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_add_points_rejects_negative_balance(conn):
    with pytest.raises(ValueError):
        add_points(conn, 1, -11)
    result = conn.execute("SELECT points FROM members WHERE id = 1").fetchone()[0]
    assert result == 10, f"punkty członka 1 po odrzuconej zmianie powinno zwrócić 10, a zwróciło {result!r}"


def test_add_points_unknown_member(conn):
    with pytest.raises(LookupError):
        add_points(conn, 99, 5)


@pytest.mark.parametrize(("member_id", "points"), [(1, "5"), (1, 1.5), (1, None), (1, True), ("1", 5)])
def test_add_points_rejects_non_int(conn, member_id, points):
    with pytest.raises(TypeError):
        add_points(conn, member_id, points)


# --- remove_member ---------------------------------------------------------------------------


def test_remove_member_deletes_member_and_registrations(conn):
    result = remove_member(conn, 1)
    assert result is True, f"remove_member(conn, 1) powinno zwrócić True, a zwróciło {result!r}"
    left = [row[0] for row in members(conn)]
    assert left == [2, 3], f"id w members(conn) po usunięciu powinno zwrócić [2, 3], a zwróciło {left!r}"
    regs = registrations(conn)
    expected = [(2, "maraton"), (3, "triathlon")]
    assert regs == expected, f"registrations(conn) po usunięciu powinno zwrócić {expected!r}, a zwróciło {regs!r}"


def test_remove_member_unknown_id(conn):
    before = members(conn)
    result = remove_member(conn, 99)
    assert result is False, f"remove_member(conn, 99) powinno zwrócić False, a zwróciło {result!r}"
    after = members(conn)
    assert after == before, f"members(conn) powinno zwrócić {before!r}, a zwróciło {after!r}"


def test_remove_member_twice(conn):
    result = [remove_member(conn, 2), remove_member(conn, 2)]
    assert result == [True, False], f"dwa razy remove_member(conn, 2) powinno zwrócić [True, False], a zwróciło {result!r}"


@pytest.mark.parametrize("member_id", ["1", None, True])
def test_remove_member_rejects_non_int(conn, member_id):
    with pytest.raises(TypeError):
        remove_member(conn, member_id)
