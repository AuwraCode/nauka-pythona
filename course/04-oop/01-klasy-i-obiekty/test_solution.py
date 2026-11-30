import pytest

from solution import BankAccount


@pytest.mark.parametrize(
    ("owner", "balance"),
    [
        ("Ala", 100),
        ("Olek", 0),  # konto bez pieniędzy
        ("Ewa", 2500.5),
    ],
)
def test_new_account_stores_attributes(owner, balance):
    account = BankAccount(owner, balance)
    call = f"BankAccount({owner!r}, {balance!r})"
    result = account.owner
    assert result == owner, f"{call}.owner powinno zwrócić {owner!r}, a zwróciło {result!r}"
    result = account.balance
    assert result == balance, f"{call}.balance powinno zwrócić {balance!r}, a zwróciło {result!r}"
    result = account.history
    assert result == [], f"{call}.history powinno zwrócić [], a zwróciło {result!r}"


def test_default_balance_is_zero():
    result = BankAccount("Ala").balance
    assert result == 0, f"BankAccount('Ala').balance powinno zwrócić 0, a zwróciło {result!r}"


@pytest.mark.parametrize("balance", [-1, -0.01])
def test_negative_initial_balance_raises_value_error(balance):
    with pytest.raises(ValueError):
        BankAccount("Ala", balance)


@pytest.mark.parametrize("balance", ["100", None, [100]])
def test_non_number_initial_balance_raises_type_error(balance):
    with pytest.raises(TypeError):
        BankAccount("Ala", balance)


@pytest.mark.parametrize(
    ("start", "amount", "expected"),
    [
        (100, 50, 150),
        (0, 20, 20),
        (100, 0.5, 100.5),  # grosze
        (10.25, 4.5, 14.75),
    ],
)
def test_deposit_returns_new_balance(start, amount, expected):
    account = BankAccount("Ala", start)
    result = account.deposit(amount)
    call = f"BankAccount('Ala', {start!r}).deposit({amount!r})"
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
    result = account.balance
    call = f"acc = BankAccount('Ala', {start!r}); acc.deposit({amount!r}); acc.balance"
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("start", "amount", "expected"),
    [
        (100, 30, 70),
        (100, 100, 0),  # całe saldo — wolno
        (50.5, 0.5, 50.0),
        (1000, 999.99, 0.01),
    ],
)
def test_withdraw_returns_new_balance(start, amount, expected):
    account = BankAccount("Ala", start)
    result = account.withdraw(amount)
    call = f"BankAccount('Ala', {start!r}).withdraw({amount!r})"
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
    result = account.balance
    call = f"acc = BankAccount('Ala', {start!r}); acc.withdraw({amount!r}); acc.balance"
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_operations_are_recorded_in_history():
    account = BankAccount("Ala", 100)
    account.deposit(50)
    account.withdraw(30)
    account.deposit(5.5)
    result = account.history
    expected = [("deposit", 50), ("withdraw", 30), ("deposit", 5.5)]
    call = "acc = BankAccount('Ala', 100); acc.deposit(50); acc.withdraw(30); acc.deposit(5.5); acc.history"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(("start", "amount"), [(100, 100.01), (0, 1), (50, 500)])
def test_withdraw_more_than_balance_raises_and_changes_nothing(start, amount):
    account = BankAccount("Ala", start)
    with pytest.raises(ValueError):
        account.withdraw(amount)
    setup = f"acc = BankAccount('Ala', {start!r}); acc.withdraw({amount!r}) → ValueError"
    result = account.balance
    assert result == start, f"{setup}; acc.balance powinno zwrócić {start!r}, a zwróciło {result!r}"
    result = account.history
    assert result == [], f"{setup}; acc.history powinno zwrócić [], a zwróciło {result!r}"


@pytest.mark.parametrize("amount", [0, -10, -0.01])
def test_deposit_rejects_non_positive_amount(amount):
    with pytest.raises(ValueError):
        BankAccount("Ala", 100).deposit(amount)


@pytest.mark.parametrize("amount", [0, -10, -0.01])
def test_withdraw_rejects_non_positive_amount(amount):
    with pytest.raises(ValueError):
        BankAccount("Ala", 100).withdraw(amount)


@pytest.mark.parametrize("amount", ["50", None, [50]])
def test_deposit_rejects_non_numbers(amount):
    with pytest.raises(TypeError):
        BankAccount("Ala", 100).deposit(amount)


@pytest.mark.parametrize("amount", ["50", None, [50]])
def test_withdraw_rejects_non_numbers(amount):
    with pytest.raises(TypeError):
        BankAccount("Ala", 100).withdraw(amount)


def test_each_account_has_its_own_history():
    first = BankAccount("Ala", 100)
    second = BankAccount("Olek", 100)
    first.deposit(10)
    result = second.history
    call = "a = BankAccount('Ala', 100); b = BankAccount('Olek', 100); a.deposit(10); b.history"
    assert result == [], f"{call} powinno zwrócić [], a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("amount", "expected_source", "expected_target"),
    [
        (30, 70, 50),
        (100, 0, 120),  # całe saldo
        (0.5, 99.5, 20.5),
    ],
)
def test_transfer_moves_money(amount, expected_source, expected_target):
    source = BankAccount("Ala", 100)
    target = BankAccount("Olek", 20)
    source.transfer(target, amount)
    setup = f"a = BankAccount('Ala', 100); b = BankAccount('Olek', 20); a.transfer(b, {amount!r})"
    result = source.balance
    assert result == pytest.approx(expected_source), (
        f"{setup}; a.balance powinno zwrócić {expected_source!r}, a zwróciło {result!r}"
    )
    result = target.balance
    assert result == pytest.approx(expected_target), (
        f"{setup}; b.balance powinno zwrócić {expected_target!r}, a zwróciło {result!r}"
    )


def test_transfer_is_recorded_in_both_histories():
    source = BankAccount("Ala", 100)
    target = BankAccount("Olek", 20)
    source.transfer(target, 30)
    setup = "a = BankAccount('Ala', 100); b = BankAccount('Olek', 20); a.transfer(b, 30)"
    result = source.history
    expected = [("withdraw", 30)]
    assert result == expected, f"{setup}; a.history powinno zwrócić {expected!r}, a zwróciło {result!r}"
    result = target.history
    expected = [("deposit", 30)]
    assert result == expected, f"{setup}; b.history powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_transfer_with_insufficient_funds_changes_nothing():
    source = BankAccount("Ala", 10)
    target = BankAccount("Olek", 20)
    with pytest.raises(ValueError):
        source.transfer(target, 50)
    setup = "a = BankAccount('Ala', 10); b = BankAccount('Olek', 20); a.transfer(b, 50) → ValueError"
    result = (source.balance, target.balance)
    expected = (10, 20)
    assert result == expected, f"{setup}; (a.balance, b.balance) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    result = target.history
    assert result == [], f"{setup}; b.history powinno zwrócić [], a zwróciło {result!r}"


@pytest.mark.parametrize("other", ["Olek", None, 123])
def test_transfer_to_non_account_raises_type_error(other):
    account = BankAccount("Ala", 100)
    with pytest.raises(TypeError):
        account.transfer(other, 10)
    result = account.balance
    call = f"acc = BankAccount('Ala', 100); acc.transfer({other!r}, 10) → TypeError; acc.balance"
    assert result == 100, f"{call} powinno zwrócić 100, a zwróciło {result!r}"


def test_transfer_to_same_account_raises_value_error():
    account = BankAccount("Ala", 100)
    with pytest.raises(ValueError):
        account.transfer(account, 10)
    result = account.history
    call = "acc = BankAccount('Ala', 100); acc.transfer(acc, 10) → ValueError; acc.history"
    assert result == [], f"{call} powinno zwrócić [], a zwróciło {result!r}"
