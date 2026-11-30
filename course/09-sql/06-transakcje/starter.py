# Transakcje: commit i rollback — uzupełnij funkcje oznaczone TODO.
# Kwoty i salda to liczby całkowite w groszach (1000 = 10,00 zł).
import sqlite3


def deposit(conn, account_id, amount):
    """Wpłaca amount groszy na konto account_id i zwraca nowe saldo.

    LookupError dla nieistniejącego konta, ValueError dla amount <= 0,
    TypeError, gdy account_id albo amount nie jest typu int (bool się nie liczy).
    Zmiana ma być zatwierdzona, a po błędzie nie może zostać otwarta transakcja.
    """
    # TODO
    pass


def transfer(conn, from_id, to_id, amount):
    """Przelewa amount groszy z from_id na to_id — w całości albo wcale.

    Zmienia oba salda, dopisuje wiersz do transfers i zwraca jego id.
    ValueError: za mało środków, to samo konto, amount <= 0. LookupError: brak konta.
    TypeError: id albo amount nie jest typu int. Po błędzie nic się nie zmienia.
    """
    # TODO: try/except z rollback() albo with conn:
    pass


def transfer_all(conn, transfers):
    """Wykonuje listę przelewów (from_id, to_id, amount) jako jedną transakcję.

    Zwraca listę id przelewów. Gdy którykolwiek się nie uda, nie zmienia się nic
    i wyjątek leci dalej. TypeError, gdy transfers nie jest listą.
    """
    # TODO: jeden commit na końcu
    pass
