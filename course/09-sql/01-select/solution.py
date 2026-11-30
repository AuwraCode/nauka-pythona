# Rozwiązanie wzorcowe — SELECT: wybieranie i sortowanie danych.


def titles_by_author(conn, author):
    """Zwraca tytuły książek autora, od najstarszej (przy tym samym roku — alfabetycznie)."""
    if not isinstance(author, str):
        raise TypeError(f"author musi być napisem, a jest typu {type(author).__name__}")
    rows = conn.execute(
        "SELECT title FROM books WHERE author = ? ORDER BY year, title",
        (author,),  # przecinek robi z nawiasów krotkę z jednym elementem
    ).fetchall()
    return [row[0] for row in rows]  # [("Solaris",), ...] -> ["Solaris", ...]


def books_within_budget(conn, budget):
    """Zwraca (tytuł, cena) książek w cenie do budget włącznie, od najtańszej."""
    # bool sprawdzamy osobno, bo isinstance(True, int) zwraca True.
    if isinstance(budget, bool) or not isinstance(budget, (int, float)):
        raise TypeError(f"budget musi być liczbą, a jest typu {type(budget).__name__}")
    if budget < 0:
        raise ValueError("budget nie może być ujemny")
    return conn.execute(
        "SELECT title, price FROM books WHERE price <= ? ORDER BY price, title",
        (budget,),
    ).fetchall()


def top_rated(conn, n):
    """Zwraca (tytuł, ocena) n najlepiej ocenianych książek; książki bez oceny pomija."""
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"n musi być typu int, a jest typu {type(n).__name__}")
    if n < 0:
        # Bez tego sprawdzenia LIMIT -1 zwróciłby w SQLite wszystkie wiersze.
        raise ValueError("n nie może być ujemne")
    return conn.execute(
        """
        SELECT title, rating
        FROM books
        WHERE rating IS NOT NULL
        ORDER BY rating DESC, title
        LIMIT ?
        """,
        (n,),
    ).fetchall()


def search_titles(conn, phrase):
    """Zwraca alfabetycznie tytuły zawierające phrase (wielkość liter A–Z bez znaczenia)."""
    if not isinstance(phrase, str):
        raise TypeError(f"phrase musi być napisem, a jest typu {type(phrase).__name__}")
    pattern = f"%{phrase}%"  # f-string buduje tu WARTOŚĆ parametru, a nie treść zapytania
    rows = conn.execute(
        "SELECT title FROM books WHERE title LIKE ? ORDER BY title",
        (pattern,),
    ).fetchall()
    return [row[0] for row in rows]
