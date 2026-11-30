# Rozwiązanie wzorcowe — JOIN: łączenie tabel.


def loans_of_reader(conn, reader_id):
    """Zwraca (tytuł, data wypożyczenia, data zwrotu) wypożyczeń czytelnika, od najstarszego."""
    if isinstance(reader_id, bool) or not isinstance(reader_id, int):
        raise TypeError(f"reader_id musi być typu int, a jest typu {type(reader_id).__name__}")
    return conn.execute(
        """
        SELECT b.title, l.loaned_on, l.returned_on
        FROM loans AS l
        JOIN books AS b ON b.id = l.book_id
        WHERE l.reader_id = ?
        ORDER BY l.loaned_on, b.title
        """,
        (reader_id,),
    ).fetchall()


def books_on_loan(conn):
    """Zwraca (tytuł, czytelnik, data wypożyczenia) książek, które jeszcze nie wróciły."""
    return conn.execute(
        """
        SELECT b.title, r.name, l.loaned_on
        FROM loans AS l
        JOIN books AS b ON b.id = l.book_id
        JOIN readers AS r ON r.id = l.reader_id
        WHERE l.returned_on IS NULL
        ORDER BY l.loaned_on, b.title
        """
    ).fetchall()


def reader_activity(conn, since):
    """Zwraca (czytelnik, liczba wypożyczeń od daty since) dla WSZYSTKICH czytelników."""
    if not isinstance(since, str):
        raise TypeError(f"since musi być napisem, a jest typu {type(since).__name__}")
    return conn.execute(
        """
        SELECT r.name, COUNT(l.id) AS loans_count  -- COUNT(l.id), bo COUNT(*) policzyłby wiersz z NULL-ami
        FROM readers AS r
        LEFT JOIN loans AS l
            ON l.reader_id = r.id
           AND l.loaned_on >= ?                     -- w ON, nie w WHERE: inaczej znikną czytelnicy z zerem
        GROUP BY r.id                               -- po id, bo dwie osoby mogą mieć to samo imię i nazwisko
        ORDER BY loans_count DESC, r.name
        """,
        (since,),
    ).fetchall()


def never_borrowed(conn):
    """Zwraca alfabetyczną listę tytułów książek, których nikt nigdy nie wypożyczył."""
    rows = conn.execute(
        """
        SELECT b.title
        FROM books AS b
        LEFT JOIN loans AS l ON l.book_id = b.id
        WHERE l.id IS NULL                          -- brak pasującego wypożyczenia
        ORDER BY b.title
        """
    ).fetchall()
    return [row[0] for row in rows]
