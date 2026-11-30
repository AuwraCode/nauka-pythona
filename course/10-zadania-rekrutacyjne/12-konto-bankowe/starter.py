# Zadanie rekrutacyjne: konto bankowe — uzupełnij kod oznaczony TODO.


class InsufficientFundsError(Exception):  # TODO: ma dziedziczyć po ValueError
    """Za mało środków na koncie."""


class BankAccount:
    """Konto bankowe: saldo w groszach (int) i historia operacji."""

    def __init__(self, owner, balance=0):
        """Konto właściciela owner z saldem początkowym balance (w groszach)."""
        # TODO
        pass

    @property
    def balance(self):
        """Bieżące saldo w groszach — tylko do odczytu."""
        # TODO
        pass

    def deposit(self, amount):
        """Wpłata amount groszy."""
        # TODO
        pass

    def withdraw(self, amount):
        """Wypłata amount groszy; InsufficientFundsError, gdy brakuje środków."""
        # TODO
        pass

    def transfer(self, target, amount):
        """Przelew amount groszy na konto target."""
        # TODO
        pass

    def history(self):
        """Lista krotek (rodzaj, kwota, saldo_po_operacji), od najstarszej."""
        # TODO
        pass
