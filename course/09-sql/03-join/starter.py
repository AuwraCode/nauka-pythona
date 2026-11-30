# JOIN: łączenie tabel — uzupełnij funkcje oznaczone TODO.
# Każda funkcja dostaje połączenie conn z tabelami readers, books i loans (schemat w treści zadania).


def loans_of_reader(conn, reader_id):
    """Zwraca listę krotek (tytuł, loaned_on, returned_on) wypożyczeń czytelnika.

    Od najstarszego wypożyczenia; tego samego dnia — alfabetycznie po tytule.
    TypeError, jeśli reader_id nie jest typu int (bool się nie liczy).
    """
    # TODO: JOIN loans z books
    pass


def books_on_loan(conn):
    """Zwraca listę krotek (tytuł, imię i nazwisko czytelnika, loaned_on) książek, które nie wróciły.

    Od najstarszego wypożyczenia; tego samego dnia — alfabetycznie po tytule.
    """
    # TODO: trzy tabele naraz
    pass


def reader_activity(conn, since):
    """Zwraca listę krotek (imię i nazwisko, liczba wypożyczeń od daty since) dla WSZYSTKICH czytelników.

    Czytelnicy bez wypożyczeń mają 0. Od największej liczby; przy remisie — alfabetycznie.
    TypeError, jeśli since nie jest napisem.
    """
    # TODO: LEFT JOIN — uważaj, gdzie stawiasz warunek na datę
    pass


def never_borrowed(conn):
    """Zwraca alfabetyczną listę tytułów książek, których nikt nigdy nie wypożyczył."""
    # TODO
    pass
