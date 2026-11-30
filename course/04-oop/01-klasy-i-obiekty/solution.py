# Rozwiązanie wzorcowe — konto bankowe.


class BankAccount:
    """Konto bankowe: właściciel, saldo i historia operacji."""

    def __init__(self, owner, balance=0):
        if not isinstance(balance, (int, float)):
            raise TypeError(f"balance musi być liczbą, a jest typu {type(balance).__name__}")
        if balance < 0:
            raise ValueError("saldo początkowe nie może być ujemne")
        self.owner = owner
        self.balance = balance
        self.history = []  # nowa lista dla każdego konta — nie w ciele klasy!

    def _check_amount(self, amount):
        """Wspólna walidacja kwoty dla wpłat i wypłat (podkreślnik: metoda do użytku wewnętrznego)."""
        if not isinstance(amount, (int, float)):
            raise TypeError(f"amount musi być liczbą, a jest typu {type(amount).__name__}")
        if amount <= 0:
            raise ValueError("kwota musi być dodatnia")

    def deposit(self, amount):
        """Wpłaca amount i zwraca nowe saldo."""
        self._check_amount(amount)
        self.balance += amount
        self.history.append(("deposit", amount))
        return self.balance

    def withdraw(self, amount):
        """Wypłaca amount i zwraca nowe saldo."""
        self._check_amount(amount)
        if amount > self.balance:  # sprawdzamy przed zmianą stanu
            raise ValueError("brak wystarczających środków")
        self.balance -= amount
        self.history.append(("withdraw", amount))
        return self.balance

    def transfer(self, other, amount):
        """Przelewa amount na konto other."""
        if not isinstance(other, BankAccount):
            raise TypeError(f"przelew możliwy tylko na BankAccount, a nie na {type(other).__name__}")
        if other is self:
            raise ValueError("nie można przelać pieniędzy na to samo konto")
        self.withdraw(amount)  # przy błędzie wyjątek przerwie przelew, zanim cokolwiek wpłacimy
        other.deposit(amount)
