import datetime
import sqlite3

import pytest

from solution import books_on_loan, loans_of_reader, never_borrowed, reader_activity

SCHEMA = """
CREATE TABLE readers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);
CREATE TABLE books (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    author TEXT NOT NULL
);
CREATE TABLE loans (
    id INTEGER PRIMARY KEY,
    book_id INTEGER NOT NULL REFERENCES books(id),
    reader_id INTEGER NOT NULL REFERENCES readers(id),
    loaned_on TEXT NOT NULL,
    returned_on TEXT
);
"""

READERS = [
    (1, "Anna Nowak"),
    (2, "Bartek Wiśniewski"),
    (3, "Celina Zając"),
    (4, "Dawid Mazur"),  # nigdy nic nie wypożyczył
    (5, "Ewa Krawczyk"),
    (6, "Anna Nowak"),  # inna osoba o tym samym imieniu i nazwisku — też bez wypożyczeń
]

BOOKS = [
    (1, "Lalka", "Bolesław Prus"),
    (2, "Solaris", "Stanisław Lem"),
    (3, "Quo vadis", "Henryk Sienkiewicz"),
    (4, "Cyberiada", "Stanisław Lem"),
    (5, "Ferdydurke", "Witold Gombrowicz"),  # nigdy niewypożyczona
    (6, "Pan Tadeusz", "Adam Mickiewicz"),
    (7, "Dziady", "Adam Mickiewicz"),  # nigdy niewypożyczona
]

# (id, book_id, reader_id, loaned_on, returned_on) — celowo nie po kolei
LOANS = [
    (1, 3, 1, "2024-03-20", "2024-04-02"),
    (2, 1, 5, "2024-04-05", None),
    (3, 2, 1, "2024-02-05", None),
    (4, 6, 5, "2024-03-03", None),
    (5, 4, 2, "2024-03-03", None),
    (6, 1, 3, "2024-02-10", "2024-03-01"),
    (7, 3, 2, "2024-01-15", "2024-02-01"),
    (8, 1, 1, "2024-01-10", "2024-01-31"),
    (9, 4, 3, "2024-02-10", "2024-02-28"),  # Celina wypożyczyła dwie książki tego samego dnia
]


def make_db(loans):
    connection = sqlite3.connect(":memory:")
    connection.executescript(SCHEMA)
    connection.executemany("INSERT INTO readers (id, name) VALUES (?, ?)", READERS)
    connection.executemany("INSERT INTO books (id, title, author) VALUES (?, ?, ?)", BOOKS)
    connection.executemany(
        "INSERT INTO loans (id, book_id, reader_id, loaned_on, returned_on) VALUES (?, ?, ?, ?, ?)", loans
    )
    connection.commit()
    return connection


@pytest.fixture
def conn():
    connection = make_db(LOANS)
    yield connection
    connection.close()


@pytest.fixture
def no_loans_conn():
    connection = make_db([])
    yield connection
    connection.close()


@pytest.mark.parametrize(
    ("reader_id", "expected"),
    [
        (
            1,
            [
                ("Lalka", "2024-01-10", "2024-01-31"),
                ("Solaris", "2024-02-05", None),  # jeszcze nie wróciła
                ("Quo vadis", "2024-03-20", "2024-04-02"),
            ],
        ),
        (2, [("Quo vadis", "2024-01-15", "2024-02-01"), ("Cyberiada", "2024-03-03", None)]),
        (3, [("Cyberiada", "2024-02-10", "2024-02-28"), ("Lalka", "2024-02-10", "2024-03-01")]),  # ten sam dzień
        (5, [("Pan Tadeusz", "2024-03-03", None), ("Lalka", "2024-04-05", None)]),
        (4, []),  # czytelnik bez wypożyczeń
        (99, []),  # nie ma takiego czytelnika
    ],
)
def test_loans_of_reader(conn, reader_id, expected):
    result = loans_of_reader(conn, reader_id)
    assert result == expected, f"loans_of_reader(conn, {reader_id}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("reader_id", ["1", 1.0, None, True])
def test_loans_of_reader_rejects_non_int(conn, reader_id):
    with pytest.raises(TypeError):
        loans_of_reader(conn, reader_id)


def test_books_on_loan(conn):
    result = books_on_loan(conn)
    expected = [
        ("Solaris", "Anna Nowak", "2024-02-05"),
        ("Cyberiada", "Bartek Wiśniewski", "2024-03-03"),  # ten sam dzień — alfabetycznie po tytule
        ("Pan Tadeusz", "Ewa Krawczyk", "2024-03-03"),
        ("Lalka", "Ewa Krawczyk", "2024-04-05"),
    ]
    assert result == expected, f"books_on_loan(conn) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_books_on_loan_without_loans(no_loans_conn):
    result = books_on_loan(no_loans_conn)
    assert result == [], f"books_on_loan(conn) powinno zwrócić [], a zwróciło {result!r}"


def test_books_on_loan_when_everything_returned():
    returned = [(1, 1, 1, "2024-01-10", "2024-01-31"), (2, 2, 3, "2024-02-01", "2024-02-20")]
    connection = make_db(returned)
    try:
        result = books_on_loan(connection)
    finally:
        connection.close()
    assert result == [], f"books_on_loan(conn) powinno zwrócić [], a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("since", "expected"),
    [
        (
            "2024-01-01",
            [
                ("Anna Nowak", 3),
                ("Bartek Wiśniewski", 2),
                ("Celina Zając", 2),
                ("Ewa Krawczyk", 2),
                ("Anna Nowak", 0),  # druga Anna Nowak — osobny czytelnik
                ("Dawid Mazur", 0),
            ],
        ),
        (
            "2024-03-03",  # wypożyczenia z tego dnia też się liczą
            [
                ("Ewa Krawczyk", 2),
                ("Anna Nowak", 1),
                ("Bartek Wiśniewski", 1),
                ("Anna Nowak", 0),
                ("Celina Zając", 0),
                ("Dawid Mazur", 0),
            ],
        ),
        (
            "2024-03-04",
            [
                ("Anna Nowak", 1),
                ("Ewa Krawczyk", 1),
                ("Anna Nowak", 0),
                ("Bartek Wiśniewski", 0),
                ("Celina Zając", 0),
                ("Dawid Mazur", 0),
            ],
        ),
        (
            "2025-01-01",  # nikt nic nie wypożyczył — wszyscy z zerem, alfabetycznie
            [
                ("Anna Nowak", 0),
                ("Anna Nowak", 0),
                ("Bartek Wiśniewski", 0),
                ("Celina Zając", 0),
                ("Dawid Mazur", 0),
                ("Ewa Krawczyk", 0),
            ],
        ),
    ],
)
def test_reader_activity(conn, since, expected):
    result = reader_activity(conn, since)
    assert result == expected, f"reader_activity(conn, {since!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_reader_activity_without_loans(no_loans_conn):
    result = reader_activity(no_loans_conn, "2024-01-01")
    expected = [
        ("Anna Nowak", 0),
        ("Anna Nowak", 0),
        ("Bartek Wiśniewski", 0),
        ("Celina Zając", 0),
        ("Dawid Mazur", 0),
        ("Ewa Krawczyk", 0),
    ]
    assert result == expected, f"reader_activity(conn, '2024-01-01') powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("since", [None, 2024, datetime.date(2024, 1, 1)])
def test_reader_activity_rejects_non_text(conn, since):
    with pytest.raises(TypeError):
        reader_activity(conn, since)


def test_never_borrowed(conn):
    result = never_borrowed(conn)
    expected = ["Dziady", "Ferdydurke"]
    assert result == expected, f"never_borrowed(conn) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_never_borrowed_without_loans(no_loans_conn):
    result = never_borrowed(no_loans_conn)
    expected = ["Cyberiada", "Dziady", "Ferdydurke", "Lalka", "Pan Tadeusz", "Quo vadis", "Solaris"]
    assert result == expected, f"never_borrowed(conn) powinno zwrócić {expected!r}, a zwróciło {result!r}"
