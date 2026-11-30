# Konto bankowe — uzupełnij metody oznaczone TODO.


class BankAccount:
    """Konto bankowe: właściciel, saldo i historia operacji."""

    def __init__(self, owner, balance=0):
        """Tworzy konto: BankAccount("Ala", 100).

        TypeError, gdy balance nie jest liczbą; ValueError, gdy jest ujemne.
        """
        # TODO: zapisz atrybuty owner, balance i history (nowa, pusta lista)
        pass

    def deposit(self, amount):
        """Wpłaca amount i zwraca nowe saldo: BankAccount("Ala", 100).deposit(50) -> 150.

        Dopisuje do historii ("deposit", amount).
        TypeError dla kwoty, która nie jest liczbą; ValueError dla amount <= 0.
        """
        # TODO
        pass

    def withdraw(self, amount):
        """Wypłaca amount i zwraca nowe saldo: BankAccount("Ala", 100).withdraw(30) -> 70.

        Dopisuje do historii ("withdraw", amount).
        TypeError dla kwoty, która nie jest liczbą; ValueError dla amount <= 0
        i dla kwoty większej niż saldo (wtedy saldo i historia się nie zmieniają).
        """
        # TODO
        pass

    def transfer(self, other, amount):
        """Przelewa amount na konto other — wykorzystaj withdraw i deposit. Niczego nie zwraca.

        TypeError, gdy other nie jest BankAccount; ValueError przy przelewie na to samo konto
        i przy braku środków (wtedy oba konta zostają bez zmian).
        """
        # TODO
        pass
