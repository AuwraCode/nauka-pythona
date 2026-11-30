import sqlite3

import pytest

from solution import books_within_budget, search_titles, titles_by_author, top_rated

# Kolejność wstawiania jest celowo „pomieszana” — bez ORDER BY wyniki wyjdą w złej kolejności.
BOOKS = [
    # (title, author, year, price, rating)
    ("Lalka", "Bolesław Prus", 1890, 39.90, 4.5),
    ("Solaris", "Stanisław Lem", 1961, 34.99, 4.7),
    ("Krew elfów", "Andrzej Sapkowski", 1994, 44.00, 4.4),
    ("Cyberiada", "Stanisław Lem", 1965, 29.99, 4.4),
    ("Quo vadis", "Henryk Sienkiewicz", 1896, 27.00, 4.3),
    ("Trzeci policjant", "Flann O'Brien", 1967, 36.00, 4.1),
    ("Ostatnie życzenie", "Andrzej Sapkowski", 1993, 42.00, 4.6),
    ("Bajki robotów", "Stanisław Lem", 1964, 24.50, None),
    ("Faraon", "Bolesław Prus", 1897, 45.00, 4.2),
    ("At Swim-Two-Birds", "Flann O'Brien", 1939, 29.99, None),
    ("Ogniem i mieczem", "Henryk Sienkiewicz", 1884, 49.90, 4.6),
    ("Powrót z gwiazd", "Stanisław Lem", 1961, 32.00, 4.0),
]

ALL_TITLES = [
    "At Swim-Two-Birds",
    "Bajki robotów",
    "Cyberiada",
    "Faraon",
    "Krew elfów",
    "Lalka",
    "Ogniem i mieczem",
    "Ostatnie życzenie",
    "Powrót z gwiazd",
    "Quo vadis",
    "Solaris",
    "Trzeci policjant",
]

SCHEMA = """
CREATE TABLE books (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    year INTEGER NOT NULL,
    price REAL NOT NULL,
    rating REAL
)
"""


@pytest.fixture
def conn():
    connection = sqlite3.connect(":memory:")
    connection.execute(SCHEMA)
    connection.executemany(
        "INSERT INTO books (title, author, year, price, rating) VALUES (?, ?, ?, ?, ?)", BOOKS
    )
    connection.commit()
    yield connection
    connection.close()


@pytest.fixture
def empty_conn():
    connection = sqlite3.connect(":memory:")
    connection.execute(SCHEMA)
    yield connection
    connection.close()


@pytest.mark.parametrize(
    ("author", "expected"),
    [
        ("Stanisław Lem", ["Powrót z gwiazd", "Solaris", "Bajki robotów", "Cyberiada"]),  # 1961 dwa razy
        ("Andrzej Sapkowski", ["Ostatnie życzenie", "Krew elfów"]),
        ("Flann O'Brien", ["At Swim-Two-Birds", "Trzeci policjant"]),  # apostrof w nazwisku
        ("Bolesław Prus", ["Lalka", "Faraon"]),
        ("Nieznany Autor", []),
        ("stanisław lem", []),  # = porównuje dokładnie, z wielkością liter
        ("x' OR '1'='1", []),  # próba SQL injection nie może zwrócić wszystkich książek
    ],
)
def test_titles_by_author(conn, author, expected):
    result = titles_by_author(conn, author)
    assert result == expected, f"titles_by_author(conn, {author!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_titles_by_author_empty_table(empty_conn):
    result = titles_by_author(empty_conn, "Stanisław Lem")
    assert result == [], f"titles_by_author(conn, 'Stanisław Lem') powinno zwrócić [], a zwróciło {result!r}"


@pytest.mark.parametrize("author", [None, 42, ["Stanisław Lem"]])
def test_titles_by_author_rejects_non_text(conn, author):
    with pytest.raises(TypeError):
        titles_by_author(conn, author)


@pytest.mark.parametrize(
    ("budget", "expected"),
    [
        (30, [("Bajki robotów", 24.5), ("Quo vadis", 27.0), ("At Swim-Two-Birds", 29.99), ("Cyberiada", 29.99)]),
        (29.99, [("Bajki robotów", 24.5), ("Quo vadis", 27.0), ("At Swim-Two-Birds", 29.99), ("Cyberiada", 29.99)]),
        (27, [("Bajki robotów", 24.5), ("Quo vadis", 27.0)]),  # cena równa budżetowi też się mieści
        (24.49, []),
        (0, []),
    ],
)
def test_books_within_budget(conn, budget, expected):
    result = books_within_budget(conn, budget)
    assert result == expected, f"books_within_budget(conn, {budget!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_books_within_budget_returns_all_books_sorted(conn):
    result = books_within_budget(conn, 1000)
    expected = sorted(((title, price) for title, _, _, price, _ in BOOKS), key=lambda book: (book[1], book[0]))
    assert result == expected, f"books_within_budget(conn, 1000) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_books_within_budget_empty_table(empty_conn):
    result = books_within_budget(empty_conn, 100)
    assert result == [], f"books_within_budget(conn, 100) powinno zwrócić [], a zwróciło {result!r}"


@pytest.mark.parametrize("budget", ["30", None, True])
def test_books_within_budget_rejects_non_numbers(conn, budget):
    with pytest.raises(TypeError):
        books_within_budget(conn, budget)


@pytest.mark.parametrize("budget", [-1, -0.01])
def test_books_within_budget_rejects_negative(conn, budget):
    with pytest.raises(ValueError):
        books_within_budget(conn, budget)


@pytest.mark.parametrize(
    ("n", "expected"),
    [
        (0, []),
        (1, [("Solaris", 4.7)]),
        (3, [("Solaris", 4.7), ("Ogniem i mieczem", 4.6), ("Ostatnie życzenie", 4.6)]),  # remis: alfabetycznie
        (
            6,
            [
                ("Solaris", 4.7),
                ("Ogniem i mieczem", 4.6),
                ("Ostatnie życzenie", 4.6),
                ("Lalka", 4.5),
                ("Cyberiada", 4.4),
                ("Krew elfów", 4.4),
            ],
        ),
    ],
)
def test_top_rated(conn, n, expected):
    result = top_rated(conn, n)
    assert result == expected, f"top_rated(conn, {n}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_top_rated_skips_books_without_rating(conn):
    # Ocenionych książek jest 10 — dwie bez oceny (NULL) nie mogą trafić do wyniku.
    result = top_rated(conn, 100)
    expected = [
        ("Solaris", 4.7),
        ("Ogniem i mieczem", 4.6),
        ("Ostatnie życzenie", 4.6),
        ("Lalka", 4.5),
        ("Cyberiada", 4.4),
        ("Krew elfów", 4.4),
        ("Quo vadis", 4.3),
        ("Faraon", 4.2),
        ("Trzeci policjant", 4.1),
        ("Powrót z gwiazd", 4.0),
    ]
    assert result == expected, f"top_rated(conn, 100) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_top_rated_empty_table(empty_conn):
    result = top_rated(empty_conn, 3)
    assert result == [], f"top_rated(conn, 3) powinno zwrócić [], a zwróciło {result!r}"


@pytest.mark.parametrize("n", [2.0, "3", None, True])
def test_top_rated_rejects_non_int(conn, n):
    with pytest.raises(TypeError):
        top_rated(conn, n)


def test_top_rated_rejects_negative(conn):
    with pytest.raises(ValueError):
        top_rated(conn, -1)


@pytest.mark.parametrize(
    ("phrase", "expected"),
    [
        ("ol", ["Solaris", "Trzeci policjant"]),
        ("OL", ["Solaris", "Trzeci policjant"]),  # wielkość liter A–Z nie ma znaczenia
        ("elf", ["Krew elfów"]),
        ("życzenie", ["Ostatnie życzenie"]),
        ("z g", ["Powrót z gwiazd"]),  # spacja to zwykły znak
        ("xyz", []),
        ("' OR 1=1 --", []),  # próba SQL injection
        ("", ALL_TITLES),  # pusta fraza pasuje do każdego tytułu
    ],
)
def test_search_titles(conn, phrase, expected):
    result = search_titles(conn, phrase)
    assert result == expected, f"search_titles(conn, {phrase!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_search_titles_empty_table(empty_conn):
    result = search_titles(empty_conn, "a")
    assert result == [], f"search_titles(conn, 'a') powinno zwrócić [], a zwróciło {result!r}"


@pytest.mark.parametrize("phrase", [None, 5])
def test_search_titles_rejects_non_text(conn, phrase):
    with pytest.raises(TypeError):
        search_titles(conn, phrase)
