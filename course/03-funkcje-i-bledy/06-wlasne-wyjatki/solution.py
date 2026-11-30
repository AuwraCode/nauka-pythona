# Rozwiązanie wzorcowe — własne wyjątki i raise ... from ....


class BankError(Exception):
    """Wspólna baza wszystkich błędów banku."""


class AccountNotFoundError(BankError):
    """Nie ma konta o podanej nazwie."""


class InsufficientFundsError(BankError):
    """Na koncie jest za mało pieniędzy."""


class InvalidAmountError(BankError):
    """Kwota jest niepoprawna: nie jest liczbą albo nie jest dodatnia."""


def is_number(value):
    """True dla int i float, ale nie dla bool."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def parse_amount(text: str) -> float:
    """Zamienia napis z kwotą na float: parse_amount(" 12,50 ") -> 12.5."""
    if not isinstance(text, str):
        # Zły typ to błąd programisty, a nie sytuacja w banku — zwykły TypeError.
        raise TypeError(f"text musi być napisem, a jest typu {type(text).__name__}")
    try:
        value = float(text.strip().replace(",", "."))
    except ValueError as error:
        # Tłumaczymy błąd techniczny na błąd z dziedziny banku, zachowując przyczynę.
        raise InvalidAmountError(f"niepoprawna kwota: {text!r}") from error
    if value <= 0:
        raise InvalidAmountError(f"kwota musi być dodatnia: {value}")
    return value


def withdraw(accounts: dict[str, float], name: str, amount: float) -> float:
    """Wypłaca amount z konta name i zwraca nowe saldo."""
    if not is_number(amount):
        raise TypeError(f"amount musi być liczbą, a jest typu {type(amount).__name__}")
    if amount <= 0:
        raise InvalidAmountError(f"kwota musi być dodatnia: {amount}")
    try:
        balance = accounts[name]
    except KeyError as error:
        raise AccountNotFoundError(f"nie ma konta: {name!r}") from error
    if balance < amount:
        raise InsufficientFundsError(f"brak środków: saldo {balance:.2f}, potrzeba {amount:.2f}")
    # Wszystkie sprawdzenia za nami — dopiero teraz zmieniamy dane.
    accounts[name] = balance - amount
    return accounts[name]


def transfer(accounts: dict[str, float], source: str, target: str, amount: float) -> tuple[float, float]:
    """Przelewa amount z konta source na target; zwraca (saldo source, saldo target)."""
    if source == target:
        raise BankError(f"przelew na to samo konto: {source!r}")  # sama klasa bazowa też jest wyjątkiem
    # Konto docelowe sprawdzamy przed wypłatą — inaczej pieniądze zniknęłyby z source.
    if target not in accounts:
        raise AccountNotFoundError(f"nie ma konta: {target!r}")
    withdraw(accounts, source, amount)  # zgłosi każdy błąd kwoty, konta source i salda
    accounts[target] += amount
    return accounts[source], accounts[target]


def try_withdraw(accounts: dict[str, float], name: str, amount: float) -> str:
    """Jak withdraw, ale zamiast błędu banku zwraca czytelny komunikat."""
    try:
        balance = withdraw(accounts, name, amount)
    except BankError as error:  # łapie wszystkie trzy podklasy naraz
        return f"{type(error).__name__}: {error}"
    return f"OK: saldo {balance:.2f}"
