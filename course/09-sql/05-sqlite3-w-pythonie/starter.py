# sqlite3 w Pythonie i SQL injection — uzupełnij funkcje oznaczone TODO.
# Każda funkcja dostaje połączenie conn z tabelą users (schemat w treści zadania).
import sqlite3


def find_user(conn, username):
    """Zwraca użytkownika jako słownik {"id", "username", "email", "city", "is_admin"} albo None.

    is_admin ma być typu bool. Nie zmieniaj conn.row_factory.
    TypeError, jeśli username nie jest napisem.
    """
    # TODO: kursor z row_factory = sqlite3.Row
    pass


def add_users(conn, users):
    """Dodaje użytkowników z listy słowników (klucze "username", "email", opcjonalnie "city").

    Zwraca liczbę dodanych użytkowników. Najpierw sprawdza wszystkie słowniki:
    TypeError, gdy users nie jest listą albo element nie jest słownikiem;
    ValueError, gdy brakuje klucza "username" albo "email" — wtedy niczego nie zapisuje.
    """
    # TODO: executemany z placeholderami :nazwa
    pass


def search_users(conn, phrase, order_by="username"):
    """Zwraca listę nazw użytkowników, których username albo email zawiera phrase.

    % i _ w phrase to zwykłe znaki. Wynik posortowany po order_by ("username", "email" albo "id").
    TypeError, gdy phrase nie jest napisem; ValueError dla każdego innego order_by.
    """
    # TODO: LIKE ... ESCAPE i nazwa kolumny wybrana z własnej listy
    pass
