# Własne wyjątki — uzupełnij kod oznaczony TODO.


# TODO: wszystkie cztery klasy dziedziczą teraz bezpośrednio po Exception.
# Ustaw właściwe klasy bazowe: BankError ma być wspólną bazą pozostałych trzech.
class BankError(Exception):
    """Wspólna baza wszystkich błędów banku."""


class AccountNotFoundError(Exception):
    """Nie ma konta o podanej nazwie."""


class InsufficientFundsError(Exception):
    """Na koncie jest za mało pieniędzy."""


class InvalidAmountError(Exception):
    """Kwota jest niepoprawna: nie jest liczbą albo nie jest dodatnia."""


def parse_amount(text: str) -> float:
    """Zamienia napis z kwotą na float: parse_amount(" 12,50 ") -> 12.5.

    InvalidAmountError (z przyczyną: oryginalnym ValueError) dla napisu, który nie jest liczbą,
    InvalidAmountError dla kwoty <= 0, TypeError, gdy text nie jest napisem.
    """
    # TODO: try / except ValueError as error: raise InvalidAmountError(...) from error
    pass


def withdraw(accounts: dict[str, float], name: str, amount: float) -> float:
    """Wypłaca amount z konta name i zwraca nowe saldo.

    withdraw({"Ala": 100.0}, "Ala", 30) -> 70.0
    TypeError / InvalidAmountError / AccountNotFoundError / InsufficientFundsError — patrz treść zadania.
    """
    # TODO
    pass


def transfer(accounts: dict[str, float], source: str, target: str, amount: float) -> tuple[float, float]:
    """Przelewa amount z konta source na target i zwraca (saldo source, saldo target).

    Przy każdym błędzie salda zostają bez zmian.
    """
    # TODO: wykorzystaj withdraw
    pass


def try_withdraw(accounts: dict[str, float], name: str, amount: float) -> str:
    """Jak withdraw, ale zamiast błędu banku zwraca komunikat.

    "OK: saldo 70.00" albo np. "InsufficientFundsError: brak środków: saldo 50.00, potrzeba 80.00"
    """
    # TODO
    pass
