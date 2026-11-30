# Rozwiązanie wzorcowe — transakcje: commit i rollback.
import sqlite3


def _check_id(value, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} musi być typu int, a jest typu {type(value).__name__}")


def _check_amount(amount):
    if isinstance(amount, bool) or not isinstance(amount, int):
        raise TypeError(f"amount musi być liczbą groszy (int), a jest typu {type(amount).__name__}")
    if amount <= 0:
        raise ValueError("amount musi być dodatnie")


def _check_transfer(from_id, to_id, amount):
    _check_id(from_id, "from_id")
    _check_id(to_id, "to_id")
    _check_amount(amount)
    if from_id == to_id:
        raise ValueError("nie można przelać pieniędzy na to samo konto")


def _apply_transfer(conn, from_id, to_id, amount):
    """Wykonuje przelew BEZ zatwierdzania — o commit albo rollback decyduje wywołujący."""
    try:
        debit = conn.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, from_id))
    except sqlite3.IntegrityError as exc:  # CHECK (balance >= 0)
        raise ValueError(f"za mało środków na koncie {from_id}") from exc
    if debit.rowcount == 0:
        raise LookupError(f"nie ma konta o id {from_id}")
    credit = conn.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, to_id))
    if credit.rowcount == 0:
        # Konto źródłowe jest już obciążone — dlatego wywołujący musi zrobić rollback.
        raise LookupError(f"nie ma konta o id {to_id}")
    cursor = conn.execute(
        "INSERT INTO transfers (from_id, to_id, amount) VALUES (?, ?, ?)", (from_id, to_id, amount)
    )
    return cursor.lastrowid


def deposit(conn, account_id, amount):
    """Wpłaca amount groszy na konto i zwraca nowe saldo."""
    _check_id(account_id, "account_id")
    _check_amount(amount)
    with conn:  # commit po udanym bloku, rollback przy wyjątku (połączenia NIE zamyka)
        row = conn.execute(
            "UPDATE accounts SET balance = balance + ? WHERE id = ? RETURNING balance",
            (amount, account_id),
        ).fetchone()
        if row is None:
            # UPDATE nic nie zmienił, ale transakcja już się zaczęła — rollback ją zamknie.
            raise LookupError(f"nie ma konta o id {account_id}")
    return row[0]


def transfer(conn, from_id, to_id, amount):
    """Przelewa amount groszy między kontami — w całości albo wcale. Zwraca id przelewu."""
    _check_transfer(from_id, to_id, amount)
    with conn:
        return _apply_transfer(conn, from_id, to_id, amount)


def transfer_all(conn, transfers):
    """Wykonuje listę przelewów jako JEDNĄ transakcję. Zwraca listę id przelewów."""
    if not isinstance(transfers, (list, tuple)):
        raise TypeError(f"transfers musi być listą, a jest typu {type(transfers).__name__}")
    ids = []
    with conn:  # jeden commit na końcu — błąd w dowolnym przelewie cofa wszystkie
        for from_id, to_id, amount in transfers:
            _check_transfer(from_id, to_id, amount)
            ids.append(_apply_transfer(conn, from_id, to_id, amount))
    return ids
