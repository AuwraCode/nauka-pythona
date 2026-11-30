# Rozwiązanie wzorcowe — INSERT, UPDATE, DELETE i ograniczenia.
import sqlite3


def create_schema(conn):
    """Tworzy tabele members i registrations z ograniczeniami i włącza klucze obce."""
    # W SQLite klucze obce są domyślnie wyłączone — włącza się je osobno dla każdego połączenia.
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute(
        """
        CREATE TABLE members (
            id INTEGER PRIMARY KEY,
            email TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            points INTEGER NOT NULL DEFAULT 0 CHECK (points >= 0)
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE registrations (
            id INTEGER PRIMARY KEY,
            member_id INTEGER NOT NULL REFERENCES members(id) ON DELETE CASCADE,
            event TEXT NOT NULL,
            UNIQUE (member_id, event)
        )
        """
    )
    conn.commit()


def _check_int(value, name):
    # bool sprawdzamy osobno, bo isinstance(True, int) zwraca True.
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} musi być typu int, a jest typu {type(value).__name__}")


def add_member(conn, email, name):
    """Dodaje członka klubu i zwraca jego id."""
    if not isinstance(email, str) or not isinstance(name, str):
        raise TypeError("email i name muszą być napisami")
    try:
        cursor = conn.execute(
            "INSERT INTO members (email, name) VALUES (?, ?)",  # points dostaje DEFAULT 0
            (email.strip().lower(), name.strip()),
        )
    except sqlite3.IntegrityError as exc:
        # Duplikat wykrywa ograniczenie UNIQUE — nie trzeba sprawdzać go wcześniej SELECT-em.
        raise ValueError(f"adres {email.strip().lower()!r} jest już zajęty") from exc
    conn.commit()
    return cursor.lastrowid


def add_points(conn, member_id, points):
    """Dodaje (albo odejmuje) punkty członkowi i zwraca jego nową liczbę punktów."""
    _check_int(member_id, "member_id")
    _check_int(points, "points")
    try:
        row = conn.execute(
            "UPDATE members SET points = points + ? WHERE id = ? RETURNING points",
            (points, member_id),
        ).fetchone()
    except sqlite3.IntegrityError as exc:
        # CHECK (points >= 0) odrzucił zmianę — cała instrukcja UPDATE się nie wykonała.
        raise ValueError("liczba punktów nie może spaść poniżej zera") from exc
    if row is None:  # UPDATE nie trafił w żaden wiersz
        raise LookupError(f"nie ma członka o id {member_id}")
    conn.commit()
    return row[0]


def remove_member(conn, member_id):
    """Usuwa członka (jego zapisy znikają dzięki ON DELETE CASCADE). Zwraca True, jeśli istniał."""
    _check_int(member_id, "member_id")
    cursor = conn.execute("DELETE FROM members WHERE id = ?", (member_id,))
    conn.commit()
    return cursor.rowcount == 1  # rowcount = liczba usuniętych wierszy z members
