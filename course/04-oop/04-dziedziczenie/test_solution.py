import pytest

from solution import Employee, Intern, Manager, total_payroll


def test_roles_are_class_attributes():
    result = (Employee.role, Manager.role, Intern.role)
    expected = ("pracownik", "kierownik", "stażysta")
    call = "(Employee.role, Manager.role, Intern.role)"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_subclasses_inherit_from_employee():
    result = (
        issubclass(Manager, Employee),
        issubclass(Intern, Employee),
        isinstance(Manager("Piotr", 9000, 12000), Employee),
    )
    expected = (True, True, True)
    call = "(issubclass(Manager, Employee), issubclass(Intern, Employee), isinstance(Manager(...), Employee))"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_employee_stores_attributes():
    employee = Employee("Anna", 5000)
    result = (employee.name, employee.monthly_salary, employee.role)
    expected = ("Anna", 5000, "pracownik")
    call = "e = Employee('Anna', 5000); (e.name, e.monthly_salary, e.role)"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("salary", "expected"),
    [
        (5000, 60000),
        (0, 0),  # zero jest dozwolone
        (4500.5, 54006.0),
    ],
)
def test_employee_annual_salary(salary, expected):
    result = Employee("Anna", salary).annual_salary()
    call = f"Employee('Anna', {salary!r}).annual_salary()"
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("salary", ["5000", None, [5000]])
def test_employee_rejects_non_number_salary(salary):
    with pytest.raises(TypeError):
        Employee("Anna", salary)


@pytest.mark.parametrize("salary", [-1, -0.01])
def test_employee_rejects_negative_salary(salary):
    with pytest.raises(ValueError):
        Employee("Anna", salary)


def test_manager_stores_attributes():
    manager = Manager("Piotr", 9000, 12000)
    result = (manager.name, manager.monthly_salary, manager.bonus, manager.role)
    expected = ("Piotr", 9000, 12000, "kierownik")
    call = "m = Manager('Piotr', 9000, 12000); (m.name, m.monthly_salary, m.bonus, m.role)"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("salary", "bonus", "expected"),
    [
        (9000, 12000, 120000),
        (9000, 0, 108000),  # bez premii — jak zwykły pracownik
        (10000.5, 1000, 121006.0),
    ],
)
def test_manager_annual_salary_includes_bonus(salary, bonus, expected):
    result = Manager("Piotr", salary, bonus).annual_salary()
    call = f"Manager('Piotr', {salary!r}, {bonus!r}).annual_salary()"
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(("salary", "error"), [(-100, ValueError), ("9000", TypeError), (None, TypeError)])
def test_manager_validates_salary_like_employee(salary, error):
    with pytest.raises(error):
        Manager("Piotr", salary, 1000)


@pytest.mark.parametrize("bonus", [-1, -500.5])
def test_manager_rejects_negative_bonus(bonus):
    with pytest.raises(ValueError):
        Manager("Piotr", 9000, bonus)


@pytest.mark.parametrize("bonus", ["1000", None])
def test_manager_rejects_non_number_bonus(bonus):
    with pytest.raises(TypeError):
        Manager("Piotr", 9000, bonus)


def test_intern_stores_attributes():
    intern = Intern("Ola", 3000, 3)
    result = (intern.name, intern.monthly_salary, intern.months, intern.role)
    expected = ("Ola", 3000, 3, "stażysta")
    call = "i = Intern('Ola', 3000, 3); (i.name, i.monthly_salary, i.months, i.role)"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("salary", "months", "expected"),
    [
        (3000, 3, 9000),
        (3000, 1, 3000),  # najkrótszy staż
        (2500, 12, 30000),  # cały rok
        (3200.5, 2, 6401.0),
    ],
)
def test_intern_annual_salary(salary, months, expected):
    result = Intern("Ola", salary, months).annual_salary()
    call = f"Intern('Ola', {salary!r}, {months!r}).annual_salary()"
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("months", [0, 13, -3])
def test_intern_rejects_months_out_of_range(months):
    with pytest.raises(ValueError):
        Intern("Ola", 3000, months)


@pytest.mark.parametrize("months", [3.5, 3.0, "3", None])
def test_intern_rejects_non_int_months(months):
    with pytest.raises(TypeError):
        Intern("Ola", 3000, months)


@pytest.mark.parametrize(("salary", "error"), [(-1, ValueError), ("3000", TypeError)])
def test_intern_validates_salary_like_employee(salary, error):
    with pytest.raises(error):
        Intern("Ola", salary, 3)


@pytest.mark.parametrize(
    ("cls", "args", "expected"),
    [
        (Employee, ("Anna", 5000), "Anna (pracownik): 60000.00 zł rocznie"),
        (Employee, ("Ewa", 4500.5), "Ewa (pracownik): 54006.00 zł rocznie"),
        (Manager, ("Piotr", 9000, 12000), "Piotr (kierownik): 120000.00 zł rocznie"),
        (Intern, ("Ola", 3000, 3), "Ola (stażysta): 9000.00 zł rocznie"),
    ],
)
def test_describe(cls, args, expected):
    result = cls(*args).describe()
    call = f"{cls.__name__}{args!r}.describe()"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("people", "expected"),
    [
        ([], 0),
        ([(Employee, ("Anna", 5000))], 60000),
        ([(Manager, ("Piotr", 9000, 12000)), (Intern, ("Ola", 3000, 3))], 129000),
        ([(Employee, ("Anna", 5000)), (Manager, ("Piotr", 9000, 12000)), (Intern, ("Ola", 3000, 3))], 189000),
    ],
)
def test_total_payroll(people, expected):
    employees = [cls(*args) for cls, args in people]
    result = total_payroll(employees)
    call = "total_payroll([" + ", ".join(f"{cls.__name__}{args!r}" for cls, args in people) + "])"
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_total_payroll_rejects_none():
    with pytest.raises(TypeError):
        total_payroll(None)
