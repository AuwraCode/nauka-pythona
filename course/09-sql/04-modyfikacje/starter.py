# INSERT, UPDATE, DELETE i ograniczenia — uzupełnij funkcje oznaczone TODO.
import sqlite3


def create_schema(conn):
    """Tworzy tabele members i registrations (schemat w treści zadania) i włącza klucze obce."""
    # TODO: PRAGMA foreign_keys = ON i dwa polecenia CREATE TABLE
    pass


def add_member(conn, email, name):
    """Dodaje członka klubu i zwraca jego id.

    E-mail zapisz małymi literami, a e-mail i imię — bez spacji na brzegach.
    ValueError, gdy e-mail jest zajęty; TypeError, gdy email albo name nie jest napisem.
    """
    # TODO: INSERT, a sqlite3.IntegrityError zamień na ValueError
    pass


def add_points(conn, member_id, points):
    """Dodaje punkty (ujemne odejmują) i zwraca nową liczbę punktów członka.

    LookupError dla nieistniejącego członka, ValueError, gdy punktów byłoby mniej niż 0,
    TypeError, gdy member_id albo points nie jest typu int (bool się nie liczy).
    """
    # TODO: UPDATE
    pass


def remove_member(conn, member_id):
    """Usuwa członka razem z jego zapisami. Zwraca True, jeśli istniał, a False, jeśli nie.

    TypeError, gdy member_id nie jest typu int (bool się nie liczy).
    """
    # TODO: DELETE
    pass
