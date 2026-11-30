# SELECT: wybieranie i sortowanie danych — uzupełnij funkcje oznaczone TODO.
# Każda funkcja dostaje gotowe połączenie conn z tabelą books (schemat w treści zadania).
# Wartości przekazuj przez placeholdery ?, nigdy przez f-stringi w treści zapytania.


def titles_by_author(conn, author):
    """Zwraca listę tytułów książek danego autora, od najstarszej.

    Przy tym samym roku wydania — alfabetycznie. Brak książek -> [].
    TypeError, jeśli author nie jest napisem.
    """
    # TODO: SELECT title ... WHERE author = ? ORDER BY ...
    pass


def books_within_budget(conn, budget):
    """Zwraca listę krotek (tytuł, cena) książek w cenie do budget włącznie.

    Od najtańszej; przy tej samej cenie — alfabetycznie po tytule.
    TypeError, jeśli budget nie jest liczbą (bool się nie liczy); ValueError dla ujemnego.
    """
    # TODO
    pass


def top_rated(conn, n):
    """Zwraca listę krotek (tytuł, ocena) n najlepiej ocenianych książek.

    Książki bez oceny (NULL) pomija; przy tej samej ocenie — alfabetycznie po tytule.
    TypeError, jeśli n nie jest typu int (bool się nie liczy); ValueError dla ujemnego n.
    """
    # TODO: pamiętaj o LIMIT
    pass


def search_titles(conn, phrase):
    """Zwraca alfabetyczną listę tytułów zawierających phrase.

    Wielkość liter A–Z nie ma znaczenia; pusta fraza pasuje do wszystkich tytułów.
    TypeError, jeśli phrase nie jest napisem.
    """
    # TODO: przyda się LIKE
    pass
