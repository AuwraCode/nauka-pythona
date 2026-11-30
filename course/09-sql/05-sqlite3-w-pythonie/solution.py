# Rozwiązanie wzorcowe — sqlite3 w Pythonie i SQL injection.
import sqlite3

# Nazw kolumn nie da się przekazać przez placeholder, więc wybieramy je z własnej, zamkniętej listy.
SORT_COLUMNS = {"username": "username", "email": "email", "id": "id"}


def find_user(conn, username):
    """Zwraca użytkownika jako słownik albo None, gdy go nie ma."""
    if not isinstance(username, str):
        raise TypeError(f"username musi być napisem, a jest typu {type(username).__name__}")
    cursor = conn.cursor()
    cursor.row_factory = sqlite3.Row  # tylko ten kursor — conn.row_factory należy do wywołującego
    try:
        row = cursor.execute(
            "SELECT id, username, email, city, is_admin FROM users WHERE username = ?",
            (username,),  # wartość nigdy nie staje się częścią SQL, więc "' OR '1'='1" nic nie zepsuje
        ).fetchone()
    finally:
        cursor.close()
    if row is None:
        return None
    user = dict(row)
    user["is_admin"] = bool(user["is_admin"])  # SQLite trzyma prawdę i fałsz jako 1 i 0
    return user


def add_users(conn, users):
    """Dodaje wielu użytkowników naraz i zwraca liczbę dodanych."""
    if not isinstance(users, (list, tuple)):
        raise TypeError(f"users musi być listą słowników, a jest typu {type(users).__name__}")
    rows = []
    for user in users:  # najpierw sprawdzamy wszystko — dopiero potem cokolwiek zapisujemy
        if not isinstance(user, dict):
            raise TypeError(f"każdy użytkownik musi być słownikiem, a jest typu {type(user).__name__}")
        missing = [key for key in ("username", "email") if key not in user]
        if missing:
            raise ValueError(f"brakuje kluczy: {', '.join(missing)}")
        rows.append({"username": user["username"], "email": user["email"], "city": user.get("city")})
    cursor = conn.executemany(
        "INSERT INTO users (username, email, city) VALUES (:username, :email, :city)",
        rows,
    )
    conn.commit()
    return cursor.rowcount  # po executemany: łączna liczba wstawionych wierszy


def escape_like(text):
    """Zamienia znaki specjalne LIKE na zwykłe znaki (ukośnik jako znak ucieczki)."""
    # Najpierw sam ukośnik — inaczej zdublowalibyśmy ukośniki dodane w kolejnych krokach.
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def search_users(conn, phrase, order_by="username"):
    """Zwraca nazwy użytkowników, których username albo email zawiera phrase (dosłownie)."""
    if not isinstance(phrase, str):
        raise TypeError(f"phrase musi być napisem, a jest typu {type(phrase).__name__}")
    if not isinstance(order_by, str) or order_by not in SORT_COLUMNS:
        raise ValueError(f"nie można sortować po {order_by!r}; dozwolone: {', '.join(SORT_COLUMNS)}")
    column = SORT_COLUMNS[order_by]  # nazwa z naszego słownika, a nie tekst od użytkownika
    rows = conn.execute(
        rf"""
        SELECT username
        FROM users
        WHERE username LIKE :pattern ESCAPE '\'
           OR email LIKE :pattern ESCAPE '\'
        ORDER BY {column}, id
        """,
        {"pattern": f"%{escape_like(phrase)}%"},
    ).fetchall()
    return [row[0] for row in rows]
