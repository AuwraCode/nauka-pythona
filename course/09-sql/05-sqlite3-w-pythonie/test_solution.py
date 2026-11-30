import sqlite3

import pytest

from solution import add_users, find_user, search_users

SCHEMA = """
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL,
    city TEXT,
    is_admin INTEGER NOT NULL DEFAULT 0
)
"""

USERS = [
    # (username, email, city, is_admin) — id nadawane po kolei od 1
    ("zenek", "zenek@firma.pl", "Poznań", 0),
    ("admin", "admin@firma.pl", "Warszawa", 1),
    ("jan_kowalski", "jan.kowalski@poczta.pl", "Kraków", 0),
    ("anna", "anna@firma.pl", None, 0),
    ("bob", "bob@example.com", "Gdańsk", 0),
    ("o'connor", "sean@example.com", "Dublin", 0),
    ("kasia", "kasia_nowak@poczta.pl", "Kraków", 0),
]

ALL_ROWS = [(i, *user) for i, user in enumerate(USERS, start=1)]

ADMIN = {"id": 2, "username": "admin", "email": "admin@firma.pl", "city": "Warszawa", "is_admin": True}

INJECTIONS = [
    "' OR '1'='1",
    "admin' --",
    "x' UNION SELECT 1, 'hacker', 'h@example.com', NULL, 1 --",
    "Robert'); DROP TABLE users;--",
]


@pytest.fixture
def conn():
    connection = sqlite3.connect(":memory:")
    connection.execute(SCHEMA)
    connection.executemany("INSERT INTO users (username, email, city, is_admin) VALUES (?, ?, ?, ?)", USERS)
    connection.commit()
    yield connection
    connection.close()


def all_rows(connection):
    return connection.execute("SELECT id, username, email, city, is_admin FROM users ORDER BY id").fetchall()


# --- find_user -------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("username", "expected"),
    [
        ("anna", {"id": 4, "username": "anna", "email": "anna@firma.pl", "city": None, "is_admin": False}),
        ("admin", ADMIN),
        ("o'connor", {"id": 6, "username": "o'connor", "email": "sean@example.com", "city": "Dublin", "is_admin": False}),
        ("nobody", None),
        ("ANNA", None),  # dokładne dopasowanie
    ],
)
def test_find_user(conn, username, expected):
    result = find_user(conn, username)
    assert result == expected, f"find_user(conn, {username!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("username", ["admin", "anna"])
def test_find_user_is_admin_is_bool(conn, username):
    user = find_user(conn, username)
    result = type(user["is_admin"]).__name__ if isinstance(user, dict) else type(user).__name__
    assert result == "bool", (
        f"type(find_user(conn, {username!r})['is_admin']) powinno zwrócić 'bool', a zwróciło {result!r}"
    )


@pytest.mark.parametrize("username", INJECTIONS)
def test_find_user_resists_sql_injection(conn, username):
    result = find_user(conn, username)
    assert result is None, f"find_user(conn, {username!r}) powinno zwrócić None, a zwróciło {result!r}"
    rows = all_rows(conn)
    assert rows == ALL_ROWS, f"tabela users po find_user(conn, {username!r}) powinno zwrócić {ALL_ROWS!r}, a zwróciło {rows!r}"
    admin = find_user(conn, "admin")  # po próbie ataku wszystko działa jak wcześniej
    assert admin == ADMIN, f"find_user(conn, 'admin') po ataku powinno zwrócić {ADMIN!r}, a zwróciło {admin!r}"


def test_find_user_keeps_connection_row_factory(conn):
    user = find_user(conn, "admin")
    assert user == ADMIN, f"find_user(conn, 'admin') powinno zwrócić {ADMIN!r}, a zwróciło {user!r}"
    result = conn.row_factory
    assert result is None, f"conn.row_factory po find_user(conn, 'admin') powinno zwrócić None, a zwróciło {result!r}"


@pytest.mark.parametrize("username", [None, 4, ["anna"]])
def test_find_user_rejects_non_text(conn, username):
    with pytest.raises(TypeError):
        find_user(conn, username)


# --- add_users -------------------------------------------------------------------------------


def test_add_users(conn):
    new_users = [
        {"username": "dawid", "email": "dawid@example.com", "city": "Łódź"},
        {"username": "ewa", "email": "ewa@example.com"},  # bez miasta -> NULL
    ]
    result = add_users(conn, new_users)
    assert result == 2, f"add_users(conn, {new_users!r}) powinno zwrócić 2, a zwróciło {result!r}"
    rows = all_rows(conn)[-2:]
    expected = [(8, "dawid", "dawid@example.com", "Łódź", 0), (9, "ewa", "ewa@example.com", None, 0)]
    assert rows == expected, f"dwa ostatnie wiersze users powinno zwrócić {expected!r}, a zwróciło {rows!r}"


def test_add_users_stores_quotes_verbatim(conn):
    tricky = [{"username": "x'); DROP TABLE users; --", "email": "x@example.com"}, {"username": "d'artagnan", "email": "d@example.com"}]
    result = add_users(conn, tricky)
    assert result == 2, f"add_users(conn, {tricky!r}) powinno zwrócić 2, a zwróciło {result!r}"
    names = [row[1] for row in all_rows(conn)]
    expected = [user[0] for user in USERS] + ["x'); DROP TABLE users; --", "d'artagnan"]
    assert names == expected, f"nazwy w tabeli users powinno zwrócić {expected!r}, a zwróciło {names!r}"


def test_add_users_empty_list(conn):
    result = add_users(conn, [])
    assert result == 0, f"add_users(conn, []) powinno zwrócić 0, a zwróciło {result!r}"
    rows = all_rows(conn)
    assert rows == ALL_ROWS, f"tabela users powinno zwrócić {ALL_ROWS!r}, a zwróciło {rows!r}"


@pytest.mark.parametrize(
    "users",
    [
        [{"username": "fred", "email": "fred@example.com"}, {"username": "gosia"}],  # drugi bez e-maila
        [{"email": "bez.nazwy@example.com"}],
    ],
)
def test_add_users_rejects_missing_keys_before_writing(conn, users):
    with pytest.raises(ValueError):
        add_users(conn, users)
    rows = all_rows(conn)
    assert rows == ALL_ROWS, f"tabela users po odrzuceniu powinno zwrócić {ALL_ROWS!r}, a zwróciło {rows!r}"


@pytest.mark.parametrize("users", [None, {"username": "dawid", "email": "d@example.com"}, ["dawid"]])
def test_add_users_rejects_wrong_types(conn, users):
    with pytest.raises(TypeError):
        add_users(conn, users)


# --- search_users ----------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("phrase", "order_by", "expected"),
    [
        ("firma", "username", ["admin", "anna", "zenek"]),
        ("FIRMA", "username", ["admin", "anna", "zenek"]),  # wielkość liter A–Z bez znaczenia
        ("firma", "id", ["zenek", "admin", "anna"]),
        ("example", "email", ["bob", "o'connor"]),  # bob@... < sean@...
        ("example", "username", ["bob", "o'connor"]),
        ("an", "username", ["anna", "jan_kowalski", "o'connor"]),  # w nazwie albo w e-mailu (sean@)
        ("an", "id", ["jan_kowalski", "anna", "o'connor"]),
        ("poczta", "email", ["jan_kowalski", "kasia"]),
        ("o'c", "username", ["o'connor"]),  # apostrof to zwykły znak
        ("", "username", ["admin", "anna", "bob", "jan_kowalski", "kasia", "o'connor", "zenek"]),
        ("", "id", ["zenek", "admin", "jan_kowalski", "anna", "bob", "o'connor", "kasia"]),
        ("xyz", "username", []),
    ],
)
def test_search_users(conn, phrase, order_by, expected):
    result = search_users(conn, phrase, order_by)
    assert result == expected, (
        f"search_users(conn, {phrase!r}, {order_by!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_search_users_default_order_is_username(conn):
    result = search_users(conn, "an")
    expected = ["anna", "jan_kowalski", "o'connor"]
    assert result == expected, f"search_users(conn, 'an') powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("phrase", "expected"),
    [
        ("_", ["jan_kowalski", "kasia"]),  # dosłowny podkreślnik, a nie „dowolny znak”
        ("%", []),  # dosłowny procent — nikt go nie ma
        ("n_k", ["jan_kowalski"]),
        ("a_n", ["kasia"]),  # kasia_nowak@...
    ],
)
def test_search_users_treats_wildcards_literally(conn, phrase, expected):
    result = search_users(conn, phrase)
    assert result == expected, f"search_users(conn, {phrase!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("phrase", INJECTIONS + ["' OR 1=1 --"])
def test_search_users_resists_sql_injection(conn, phrase):
    result = search_users(conn, phrase)
    assert result == [], f"search_users(conn, {phrase!r}) powinno zwrócić [], a zwróciło {result!r}"
    rows = all_rows(conn)
    assert rows == ALL_ROWS, f"tabela users po wyszukiwaniu powinno zwrócić {ALL_ROWS!r}, a zwróciło {rows!r}"


@pytest.mark.parametrize(
    "order_by",
    ["username; DROP TABLE users", "id DESC", "city", "(SELECT email FROM users)", "USERNAME", "", None],
)
def test_search_users_rejects_unknown_sort_column(conn, order_by):
    with pytest.raises(ValueError):
        search_users(conn, "a", order_by)
    rows = all_rows(conn)
    assert rows == ALL_ROWS, f"tabela users po odrzuceniu powinno zwrócić {ALL_ROWS!r}, a zwróciło {rows!r}"


@pytest.mark.parametrize("phrase", ["\\", "t\\e"])
def test_search_users_treats_backslash_literally(conn, phrase):
    conn.execute("INSERT INTO users (username, email) VALUES (?, ?)", ("kot\\ek", "mruczek@example.com"))
    result = search_users(conn, phrase)
    expected = ["kot\\ek"]
    assert result == expected, f"search_users(conn, {phrase!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_search_users_keeps_connection_row_factory(conn):
    names = search_users(conn, "firma")
    expected = ["admin", "anna", "zenek"]
    assert names == expected, f"search_users(conn, 'firma') powinno zwrócić {expected!r}, a zwróciło {names!r}"
    result = conn.row_factory
    assert result is None, f"conn.row_factory po search_users(conn, 'firma') powinno zwrócić None, a zwróciło {result!r}"


@pytest.mark.parametrize("phrase", [None, 5])
def test_search_users_rejects_non_text(conn, phrase):
    with pytest.raises(TypeError):
        search_users(conn, phrase)
