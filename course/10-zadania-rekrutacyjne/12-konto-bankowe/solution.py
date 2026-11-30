# Rozwiązanie wzorcowe — konto bankowe.
# deposit, withdraw i transfer działają w czasie O(1); history() kopiuje listę — O(h) dla h operacji.


class InsufficientFundsError(ValueError):
    """Za mało środków na koncie, żeby wykonać operację."""


def _check_int(value, name):
    # bool sprawdzamy osobno, bo isinstance(True, int) zwraca True.
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} musi być liczbą całkowitą groszy, a jest typu {type(value).__name__}")


def _check_amount(amount):
    """Kwota operacji: dodatnia liczba całkowita groszy."""
    _check_int(amount, "amount")
    if amount <= 0:
        raise ValueError(f"kwota musi być większa od zera, a jest {amount}")


class BankAccount:
    """Konto bankowe: saldo w groszach (int) i historia operacji."""

    def __init__(self, owner, balance=0):
        if not isinstance(owner, str):
            raise TypeError(f"owner musi być napisem, a jest typu {type(owner).__name__}")
        if not owner.strip():
            raise ValueError("owner nie może być pusty")
        _check_int(balance, "balance")
        if balance < 0:
            raise ValueError(f"saldo początkowe nie może być ujemne, a jest {balance}")
        self.owner = owner
        self._balance = balance
        # Lista tworzona w __init__: każde konto ma własną historię (nie wspólny atrybut klasy).
        self._history = []  # krotki (rodzaj, kwota, saldo po operacji)

    @property
    def balance(self):
        """Saldo w groszach — property bez settera, więc przypisanie zgłosi AttributeError."""
        return self._balance

    def history(self):
        """Kopia historii — zmiany zwróconej listy nie dotykają konta."""
        return list(self._history)

    def deposit(self, amount):
        """Wpłata amount groszy."""
        _check_amount(amount)
        self._change(amount, "deposit", amount)

    def withdraw(self, amount):
        """Wypłata amount groszy; InsufficientFundsError, gdy brakuje środków."""
        _check_amount(amount)
        self._ensure_funds(amount)
        self._change(-amount, "withdraw", amount)

    def transfer(self, target, amount):
        """Przelew amount groszy na konto target."""
        if not isinstance(target, BankAccount):
            raise TypeError(f"target musi być kontem BankAccount, a jest typu {type(target).__name__}")
        if target is self:
            raise ValueError("nie można zrobić przelewu na to samo konto")
        _check_amount(amount)
        self._ensure_funds(amount)
        # Wszystkie sprawdzenia są przed pierwszą zmianą, więc nieudany przelew nie zmienia żadnego konta.
        self._change(-amount, "transfer_out", amount)
        target._change(amount, "transfer_in", amount)

    def _ensure_funds(self, amount):
        if amount > self._balance:
            raise InsufficientFundsError(f"brak środków: saldo {self._balance}, potrzeba {amount}")

    def _change(self, delta, kind, amount):
        """Zmienia saldo o delta i zapisuje operację w historii."""
        self._balance += delta
        self._history.append((kind, amount, self._balance))
