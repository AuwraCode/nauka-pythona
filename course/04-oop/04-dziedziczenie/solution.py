# Rozwiązanie wzorcowe — pracownicy.


def _check_money(value, what):
    """Wspólna walidacja kwot: TypeError dla nie-liczb, ValueError dla wartości ujemnych."""
    if not isinstance(value, (int, float)):
        raise TypeError(f"{what} musi być liczbą, a jest typu {type(value).__name__}")
    if value < 0:
        raise ValueError(f"{what} nie może być ujemna")


class Employee:
    """Pracownik z miesięczną pensją."""

    role = "pracownik"  # atrybut klasy — podklasy go nadpisują

    def __init__(self, name, monthly_salary):
        _check_money(monthly_salary, "pensja")
        self.name = name
        self.monthly_salary = monthly_salary

    def annual_salary(self):
        return self.monthly_salary * 12

    def describe(self):
        # self.role i self.annual_salary() pochodzą z klasy obiektu — także z podklasy.
        return f"{self.name} ({self.role}): {self.annual_salary():.2f} zł rocznie"


class Manager(Employee):
    """Kierownik: zarobki jak u pracownika plus roczna premia."""

    role = "kierownik"

    def __init__(self, name, monthly_salary, bonus):
        super().__init__(name, monthly_salary)  # Employee ustawia i sprawdza swoje atrybuty
        _check_money(bonus, "premia")
        self.bonus = bonus

    def annual_salary(self):
        return super().annual_salary() + self.bonus  # rozszerzamy wersję rodzica


class Intern(Employee):
    """Stażysta: pensja tylko przez kilka miesięcy w roku."""

    role = "stażysta"

    def __init__(self, name, monthly_salary, months):
        super().__init__(name, monthly_salary)
        if not isinstance(months, int):
            raise TypeError(f"months musi być typu int, a jest typu {type(months).__name__}")
        if not 1 <= months <= 12:
            raise ValueError("staż trwa od 1 do 12 miesięcy")
        self.months = months

    def annual_salary(self):
        return self.monthly_salary * self.months  # całkowicie własna wersja — bez super()


def total_payroll(employees):
    """Suma rocznych zarobków wszystkich osób z listy."""
    total = 0
    for employee in employees:  # dla None Python sam zgłosi TypeError
        total += employee.annual_salary()  # polimorfizm: każda klasa liczy po swojemu
    return total
