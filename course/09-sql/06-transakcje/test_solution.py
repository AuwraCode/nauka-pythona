import sqlite3

import pytest

from solution import deposit, transfer, transfer_all

SCHEMA = """
CREATE TABLE accounts (
    id INTEGER PRIMARY KEY,
    owner TEXT NOT NULL,
    balance INTEGER NOT NULL CHECK (balance >= 0)
);
CREATE TABLE transfers (
    id INTEGER PRIMARY KEY,
    from_id INTEGER NOT NULL REFERENCES accounts(id),
    to_id INTEGER NOT NULL REFERENCES accounts(id),
    amount INTEGER NOT NULL CHECK (amount > 0)
);
INSERT INTO accounts (id, owner, balance) VALUES (1, 'Anna', 10000), (2, 'Bartek', 2500), (3, 'Celina', 0);
"""

START = {1: 10000, 2: 2500, 3: 0}  # saldo w groszach


@pytest.fixture
def conn():
    connection = sqlite3.connect(":memory:")
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA)
    yield connection
    connection.close()


def balances(connection):
    return dict(connection.execute("SELECT id, balance FROM accounts ORDER BY id").fetchall())


def transfers_log(connection):
    return connection.execute("SELECT from_id, to_id, amount FROM transfers ORDER BY id").fetchall()


def assert_committed(connection, call, expected_balances):
    """Sprawdza, że po wywołaniu nie ma otwartej transakcji, a zmiany przetrwały rollback."""
    in_transaction = connection.in_transaction
    assert in_transaction is False, f"conn.in_transaction po {call} powinno zwrócić False, a zwróciło {in_transaction!r}"
    connection.rollback()  # niezatwierdzone zmiany zniknęłyby właśnie tutaj
    result = balances(connection)
    assert result == expected_balances, (
        f"balances(conn) po {call} i rollback() powinno zwrócić {expected_balances!r}, a zwróciło {result!r}"
    )


def assert_unchanged(connection, call):
    """Sprawdza, że nieudane wywołanie niczego nie zmieniło i nie zostawiło otwartej transakcji."""
    result = balances(connection)
    assert result == START, f"balances(conn) po nieudanym {call} powinno zwrócić {START!r}, a zwróciło {result!r}"
    log = transfers_log(connection)
    assert log == [], f"transfers_log(conn) po nieudanym {call} powinno zwrócić [], a zwróciło {log!r}"
    in_transaction = connection.in_transaction
    assert in_transaction is False, (
        f"conn.in_transaction po nieudanym {call} powinno zwrócić False, a zwróciło {in_transaction!r}"
    )


# --- deposit ---------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("account_id", "amount", "expected"),
    [(3, 1500, 1500), (1, 1, 10001), (2, 7500, 10000)],
)
def test_deposit(conn, account_id, amount, expected):
    result = deposit(conn, account_id, amount)
    assert result == expected, f"deposit(conn, {account_id}, {amount}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_deposit_is_committed(conn):
    deposit(conn, 3, 1500)
    assert_committed(conn, "deposit(conn, 3, 1500)", {1: 10000, 2: 2500, 3: 1500})


def test_deposit_unknown_account(conn):
    with pytest.raises(LookupError):
        deposit(conn, 99, 1000)
    assert_unchanged(conn, "deposit(conn, 99, 1000)")


@pytest.mark.parametrize("amount", [0, -100])
def test_deposit_rejects_non_positive_amount(conn, amount):
    with pytest.raises(ValueError):
        deposit(conn, 1, amount)
    assert_unchanged(conn, f"deposit(conn, 1, {amount})")


@pytest.mark.parametrize(("account_id", "amount"), [(1, "100"), (1, 1.5), (1, None), (1, True), ("1", 100), (None, 100)])
def test_deposit_rejects_wrong_types(conn, account_id, amount):
    with pytest.raises(TypeError):
        deposit(conn, account_id, amount)


# --- transfer --------------------------------------------------------------------------------


def test_transfer(conn):
    result = transfer(conn, 1, 3, 2500)
    assert result == 1, f"transfer(conn, 1, 3, 2500) powinno zwrócić 1, a zwróciło {result!r}"
    assert_committed(conn, "transfer(conn, 1, 3, 2500)", {1: 7500, 2: 2500, 3: 2500})
    log = transfers_log(conn)
    assert log == [(1, 3, 2500)], f"transfers_log(conn) powinno zwrócić [(1, 3, 2500)], a zwróciło {log!r}"


def test_transfer_whole_balance(conn):
    result = [transfer(conn, 2, 1, 2500), transfer(conn, 1, 3, 100)]  # saldo dokładnie 0 jest dozwolone
    assert result == [1, 2], f"transfer(conn, 2, 1, 2500), transfer(conn, 1, 3, 100) powinno zwrócić [1, 2], a zwróciło {result!r}"
    assert_committed(conn, "dwóch przelewach", {1: 12400, 2: 0, 3: 100})


@pytest.mark.parametrize(
    ("from_id", "to_id", "amount", "error"),
    [
        (2, 3, 2501, ValueError),  # za mało środków — brakuje 1 grosza
        (3, 1, 1, ValueError),  # puste konto
        (1, 99, 1000, LookupError),  # brak konta docelowego: obciążenie konta 1 trzeba cofnąć
        (99, 1, 1000, LookupError),  # brak konta źródłowego
        (1, 1, 1000, ValueError),  # to samo konto
        (1, 2, 0, ValueError),
        (1, 2, -500, ValueError),
    ],
)
def test_transfer_failure_changes_nothing(conn, from_id, to_id, amount, error):
    with pytest.raises(error):
        transfer(conn, from_id, to_id, amount)
    assert_unchanged(conn, f"transfer(conn, {from_id}, {to_id}, {amount})")


def test_failed_transfer_is_not_committed_by_the_next_one(conn):
    # Bez rollback() obciążenie konta 1 z nieudanego przelewu zostałoby zatwierdzone przy następnym commit().
    with pytest.raises(LookupError):
        transfer(conn, 1, 99, 1000)
    transfer(conn, 2, 3, 500)
    assert_committed(conn, "nieudanym i udanym przelewie", {1: 10000, 2: 2000, 3: 500})


@pytest.mark.parametrize(("from_id", "to_id", "amount"), [(1, 2, "100"), (1, 2, 10.5), (1, 2, None), ("1", 2, 100), (1, None, 100)])
def test_transfer_rejects_wrong_types(conn, from_id, to_id, amount):
    with pytest.raises(TypeError):
        transfer(conn, from_id, to_id, amount)
    assert_unchanged(conn, f"transfer(conn, {from_id!r}, {to_id!r}, {amount!r})")


# --- transfer_all ----------------------------------------------------------------------------


def test_transfer_all(conn):
    # Drugi przelew jest możliwy tylko dzięki pierwszemu (Celina zaczyna z zerem).
    batch = [(1, 3, 5000), (3, 2, 3000), (2, 1, 500)]
    result = transfer_all(conn, batch)
    assert result == [1, 2, 3], f"transfer_all(conn, {batch!r}) powinno zwrócić [1, 2, 3], a zwróciło {result!r}"
    assert_committed(conn, f"transfer_all(conn, {batch!r})", {1: 5500, 2: 5000, 3: 2000})
    log = transfers_log(conn)
    assert log == batch, f"transfers_log(conn) powinno zwrócić {batch!r}, a zwróciło {log!r}"


def test_transfer_all_empty_list(conn):
    result = transfer_all(conn, [])
    assert result == [], f"transfer_all(conn, []) powinno zwrócić [], a zwróciło {result!r}"
    assert_unchanged(conn, "transfer_all(conn, [])")


@pytest.mark.parametrize(
    ("batch", "error"),
    [
        ([(1, 2, 1000), (2, 3, 500), (3, 1, 9999)], ValueError),  # trzeci: za mało środków
        ([(1, 2, 1000), (2, 42, 100)], LookupError),  # drugi: nie ma konta 42
        ([(1, 2, 1000), (2, 3, 0)], ValueError),  # drugi: kwota 0
        ([(1, 2, 1000), (2, 2, 100)], ValueError),  # drugi: to samo konto
        ([(1, 2, 1000), (2, 3, "100")], TypeError),  # drugi: kwota jako napis
    ],
)
def test_transfer_all_is_all_or_nothing(conn, batch, error):
    with pytest.raises(error):
        transfer_all(conn, batch)
    assert_unchanged(conn, f"transfer_all(conn, {batch!r})")


def test_failed_batch_is_not_committed_by_the_next_transfer(conn):
    with pytest.raises(ValueError):
        transfer_all(conn, [(1, 2, 1000), (3, 1, 50)])
    transfer(conn, 1, 3, 100)
    assert_committed(conn, "nieudanej paczce i udanym przelewie", {1: 9900, 2: 2500, 3: 100})


@pytest.mark.parametrize("batch", [None, "1,2,100", 42])
def test_transfer_all_rejects_non_list(conn, batch):
    with pytest.raises(TypeError):
        transfer_all(conn, batch)
