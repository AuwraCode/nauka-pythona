import pytest

from solution import BankAccount, InsufficientFundsError

# Testy z @pytest.mark.public to jawne przykłady z treści zadania — w Livecodingu można je
# uruchamiać w trakcie. Pozostałe (ukryte) sprawdza dopiero zatwierdzenie.

EXAMPLE = 'BankAccount("Anna", 10_000), deposit(5_000), withdraw(2_000)'


def example_account():
    account = BankAccount("Anna", 10_000)
    account.deposit(5_000)
    account.withdraw(2_000)
    return account


@pytest.mark.public
def test_example_balance_and_history():
    account = example_account()
    result = account.balance
    assert result == 13000, f"balance po {EXAMPLE} powinno zwrócić {13000!r}, a zwróciło {result!r}"
    expected = [("deposit", 5000, 15000), ("withdraw", 2000, 13000)]
    result = account.history()
    assert result == expected, f"history() po {EXAMPLE} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.public
def test_example_insufficient_funds():
    account = example_account()
    with pytest.raises(InsufficientFundsError):
        account.withdraw(20_000)
    result = account.balance
    assert result == 13000, f"balance po nieudanym withdraw(20_000) powinno zwrócić {13000!r}, a zwróciło {result!r}"


@pytest.mark.public
def test_example_transfer():
    account = example_account()
    savings = BankAccount("Anna")
    account.transfer(savings, 3_000)
    history = f"{EXAMPLE}, transfer(savings, 3_000)"
    result = account.balance
    assert result == 10000, f"account.balance po {history} powinno zwrócić {10000!r}, a zwróciło {result!r}"
    result = savings.balance
    assert result == 3000, f"savings.balance po {history} powinno zwrócić {3000!r}, a zwróciło {result!r}"
    expected = [("transfer_in", 3000, 3000)]
    result = savings.history()
    assert result == expected, f"savings.history() po {history} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_new_account():
    account = BankAccount("Anna")
    result = account.owner
    assert result == "Anna", f'BankAccount("Anna").owner powinno zwrócić {"Anna"!r}, a zwróciło {result!r}'
    result = account.balance
    assert result == 0, f'BankAccount("Anna").balance powinno zwrócić {0!r}, a zwróciło {result!r}'
    result = account.history()
    assert result == [], f'BankAccount("Anna").history() powinno zwrócić {[]!r}, a zwróciło {result!r}'


def test_initial_balance_is_not_an_operation():
    account = BankAccount("Bartek", 500)
    result = account.balance
    assert result == 500, f'BankAccount("Bartek", 500).balance powinno zwrócić {500!r}, a zwróciło {result!r}'
    result = account.history()
    assert result == [], f'BankAccount("Bartek", 500).history() powinno zwrócić {[]!r}, a zwróciło {result!r}'


def test_withdraw_whole_balance():
    account = BankAccount("Anna", 100)
    account.withdraw(100)
    result = account.balance
    assert result == 0, f'balance po BankAccount("Anna", 100), withdraw(100) powinno zwrócić {0!r}, a zwróciło {result!r}'
    expected = [("withdraw", 100, 0)]
    result = account.history()
    assert result == expected, (
        f'history() po BankAccount("Anna", 100), withdraw(100) powinno zwrócić {expected!r}, a zwróciło {result!r}'
    )


def test_insufficient_funds_error_is_a_value_error():
    account = BankAccount("Anna", 100)
    with pytest.raises(ValueError):
        account.withdraw(101)


def test_failed_operations_are_not_recorded():
    account = example_account()
    for operation in (lambda: account.deposit(0), lambda: account.withdraw(-5), lambda: account.withdraw(99_999)):
        with pytest.raises(ValueError):
            operation()
    expected = [("deposit", 5000, 15000), ("withdraw", 2000, 13000)]
    result = account.history()
    assert result == expected, (
        f"history() po {EXAMPLE} i trzech nieudanych operacjach powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )
    result = account.balance
    assert result == 13000, (
        f"balance po {EXAMPLE} i trzech nieudanych operacjach powinno zwrócić {13000!r}, a zwróciło {result!r}"
    )


def test_history_returns_a_copy():
    account = example_account()
    account.history().append(("deposit", 1, 1))
    account.history().clear()
    expected = [("deposit", 5000, 15000), ("withdraw", 2000, 13000)]
    result = account.history()
    assert result == expected, (
        f"history() po {EXAMPLE} i zmianach zwróconych list powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_many_deposits():
    account = BankAccount("Anna")
    for amount in range(1, 101):
        account.deposit(amount)
    history = 'BankAccount("Anna") i deposit(i) dla i od 1 do 100'
    result = account.balance
    assert result == 5050, f"balance po {history} powinno zwrócić {5050!r}, a zwróciło {result!r}"
    result = len(account.history())
    assert result == 100, f"len(history()) po {history} powinno zwrócić {100!r}, a zwróciło {result!r}"
    expected = ("deposit", 100, 5050)
    result = account.history()[-1]
    assert result == expected, f"history()[-1] po {history} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_accounts_are_independent():
    first, second = BankAccount("Anna"), BankAccount("Bartek")
    first.deposit(100)
    result = second.history()
    assert result == [], f"second.history() po first.deposit(100) powinno zwrócić {[]!r}, a zwróciło {result!r}"
    result = second.balance
    assert result == 0, f"second.balance po first.deposit(100) powinno zwrócić {0!r}, a zwróciło {result!r}"


def test_failed_transfer_changes_nothing():
    sender, receiver = BankAccount("Anna", 1000), BankAccount("Bartek", 50)
    with pytest.raises(InsufficientFundsError):
        sender.transfer(receiver, 5000)
    for name, account, balance in (("sender", sender, 1000), ("receiver", receiver, 50)):
        result = account.balance
        assert result == balance, (
            f"{name}.balance po nieudanym transfer(receiver, 5000) powinno zwrócić {balance!r}, a zwróciło {result!r}"
        )
        result = account.history()
        assert result == [], (
            f"{name}.history() po nieudanym transfer(receiver, 5000) powinno zwrócić {[]!r}, a zwróciło {result!r}"
        )


def test_balance_is_read_only():
    account = BankAccount("Anna", 1000)
    with pytest.raises(AttributeError):
        account.balance = 5


@pytest.mark.parametrize("owner", ["", "   "])
def test_rejects_empty_owner(owner):
    with pytest.raises(ValueError):
        BankAccount(owner)


@pytest.mark.parametrize("owner", [None, 123])
def test_rejects_non_text_owner(owner):
    with pytest.raises(TypeError):
        BankAccount(owner)


def test_rejects_negative_initial_balance():
    with pytest.raises(ValueError):
        BankAccount("Anna", -1)


@pytest.mark.parametrize("balance", ["100", 10.5, True, None])
def test_rejects_non_integer_initial_balance(balance):
    with pytest.raises(TypeError):
        BankAccount("Anna", balance)


@pytest.mark.parametrize("amount", [0, -100])
def test_operations_reject_non_positive_amount(amount):
    account = BankAccount("Anna", 1000)
    with pytest.raises(ValueError):
        account.deposit(amount)
    with pytest.raises(ValueError):
        account.withdraw(amount)
    with pytest.raises(ValueError):
        account.transfer(BankAccount("Bartek"), amount)


@pytest.mark.parametrize("amount", [10.5, "100", None, True])
def test_operations_reject_non_integer_amount(amount):
    account = BankAccount("Anna", 1000)
    with pytest.raises(TypeError):
        account.deposit(amount)
    with pytest.raises(TypeError):
        account.withdraw(amount)
    with pytest.raises(TypeError):
        account.transfer(BankAccount("Bartek"), amount)


@pytest.mark.parametrize("target", ["Bartek", None])
def test_transfer_rejects_non_account_target(target):
    account = BankAccount("Anna", 1000)
    with pytest.raises(TypeError):
        account.transfer(target, 10)


def test_transfer_to_same_account_is_rejected():
    account = BankAccount("Anna", 1000)
    with pytest.raises(ValueError):
        account.transfer(account, 10)
