# Pracownicy — uzupełnij klasy i funkcję oznaczone TODO.


class Employee:
    """Pracownik z miesięczną pensją."""

    # TODO: atrybut klasy role = "pracownik"

    def __init__(self, name, monthly_salary):
        """Employee("Anna", 5000).

        TypeError, gdy pensja nie jest liczbą; ValueError, gdy jest ujemna.
        """
        # TODO
        pass

    def annual_salary(self):
        """Roczne zarobki: Employee("Anna", 5000).annual_salary() -> 60000."""
        # TODO
        pass

    def describe(self):
        """Employee("Anna", 5000).describe() -> "Anna (pracownik): 60000.00 zł rocznie"."""
        # TODO
        pass


class Manager(Employee):
    """Kierownik: zarobki jak u pracownika plus roczna premia."""

    # TODO: role = "kierownik"

    def __init__(self, name, monthly_salary, bonus):
        """Manager("Piotr", 9000, 12000) — wywołaj super().__init__.

        TypeError, gdy premia nie jest liczbą; ValueError, gdy jest ujemna.
        """
        # TODO
        pass

    def annual_salary(self):
        """Zarobki pracownika plus premia: Manager("Piotr", 9000, 12000).annual_salary() -> 120000."""
        # TODO
        pass


class Intern(Employee):
    """Stażysta: pensja tylko przez kilka miesięcy w roku."""

    # TODO: role = "stażysta"

    def __init__(self, name, monthly_salary, months):
        """Intern("Ola", 3000, 3) — wywołaj super().__init__.

        TypeError, gdy months nie jest int; ValueError, gdy jest spoza zakresu 1–12.
        """
        # TODO
        pass

    def annual_salary(self):
        """Pensja razy liczba miesięcy stażu: Intern("Ola", 3000, 3).annual_salary() -> 9000."""
        # TODO
        pass


def total_payroll(employees):
    """Suma rocznych zarobków wszystkich osób z listy: total_payroll([]) -> 0."""
    # TODO
    pass
