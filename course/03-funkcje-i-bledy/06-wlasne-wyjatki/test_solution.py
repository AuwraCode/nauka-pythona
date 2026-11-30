import pytest

from solution import (
    AccountNotFoundError,
    BankError,
    InsufficientFundsError,
    InvalidAmountError,
    parse_amount,
    transfer,
    try_withdraw,
    withdraw,
)


def make_accounts():
    """Świeże konta dla każdego testu — testy nie wpływają na siebie nawzajem."""
    return {"Ala": 100.0, "Ola": 50.0, "Ewa": 0.0}


def check_message(error, expected, call):
    message = str(error)
    assert message == expected, f"str(błąd) z {call} powinno zwrócić {expected!r}, a zwróciło {message!r}"


@pytest.mark.parametrize(
    ("child", "parent", "expected"),
    [
        (BankError, Exception, True),
        (AccountNotFoundError, BankError, True),
        (InsufficientFundsError, BankError, True),
        (InvalidAmountError, BankError, True),
        (InsufficientFundsError, AccountNotFoundError, False),  # rodzeństwo, a nie rodzic
    ],
    ids=lambda value: value.__name__ if isinstance(value, type) else str(value),
)
def test_exception_hierarchy(child, parent, expected):
    result = issubclass(child, parent)
    assert result == expected, (
        f"issubclass({child.__name__}, {parent.__name__}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [("12.50", 12.5), (" 12,50 ", 12.5), ("100", 100.0), ("0.01", 0.01), ("7,5", 7.5)],
)
def test_parse_amount(text, expected):
    result = parse_amount(text)
    assert result == pytest.approx(expected), (
        f"parse_amount({text!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("text", ["abc", "", "12,5,0", "12 zł"])
def test_parse_amount_rejects_invalid_text(text):
    with pytest.raises(InvalidAmountError, match="niepoprawna kwota") as exc_info:
        parse_amount(text)
    check_message(exc_info.value, f"niepoprawna kwota: {text!r}", f"parse_amount({text!r})")
    cause = exc_info.value.__cause__
    # raise ... from error: oryginalny ValueError z float() zostaje zapamiętany jako przyczyna.
    assert isinstance(cause, ValueError), (
        f"__cause__ błędu z parse_amount({text!r}) powinno zwrócić ValueError, a zwróciło {cause!r}"
    )


@pytest.mark.parametrize("text", ["-5", "0", "0,00"])
def test_parse_amount_rejects_non_positive(text):
    with pytest.raises(InvalidAmountError, match="^kwota musi być dodatnia"):
        parse_amount(text)


@pytest.mark.parametrize("text", [None, 12.5, ["12"]])
def test_parse_amount_rejects_non_text(text):
    # Zły typ to zwykły TypeError, a nie błąd banku.
    with pytest.raises(TypeError):
        parse_amount(text)


@pytest.mark.parametrize(
    ("name", "amount", "expected_balance"),
    [("Ala", 30, 70.0), ("Ala", 100, 0.0), ("Ola", 12.5, 37.5), ("Ala", 0.5, 99.5)],
)
def test_withdraw(name, amount, expected_balance):
    accounts = make_accounts()
    result = withdraw(accounts, name, amount)
    assert result == pytest.approx(expected_balance), (
        f"withdraw(accounts, {name!r}, {amount!r}) powinno zwrócić {expected_balance!r}, a zwróciło {result!r}"
    )
    stored = accounts[name]
    assert stored == pytest.approx(expected_balance), (
        f"accounts[{name!r}] po withdraw(accounts, {name!r}, {amount!r}) powinno zwrócić "
        f"{expected_balance!r}, a zwróciło {stored!r}"
    )


@pytest.mark.parametrize(
    ("name", "amount", "error", "expected_message"),
    [
        ("Ola", 80, InsufficientFundsError, "brak środków: saldo 50.00, potrzeba 80.00"),
        ("Ola", 50.01, InsufficientFundsError, "brak środków: saldo 50.00, potrzeba 50.01"),
        ("Ewa", 1, InsufficientFundsError, "brak środków: saldo 0.00, potrzeba 1.00"),
        ("Jan", 10, AccountNotFoundError, "nie ma konta: 'Jan'"),
        ("Ala", 0, InvalidAmountError, "kwota musi być dodatnia: 0"),
        ("Ala", -5, InvalidAmountError, "kwota musi być dodatnia: -5"),
        ("Jan", -5, InvalidAmountError, "kwota musi być dodatnia: -5"),  # kwotę sprawdzasz przed kontem
    ],
    ids=["too-little", "one-grosz-short", "empty-account", "no-account", "zero", "negative", "negative-and-no-account"],
)
def test_withdraw_errors(name, amount, error, expected_message):
    accounts = make_accounts()
    with pytest.raises(error) as exc_info:
        withdraw(accounts, name, amount)
    check_message(exc_info.value, expected_message, f"withdraw(accounts, {name!r}, {amount!r})")
    assert accounts == make_accounts(), (
        f"accounts po nieudanym withdraw(accounts, {name!r}, {amount!r}) powinno zwrócić "
        f"{make_accounts()!r}, a zwróciło {accounts!r}"
    )


def test_withdraw_missing_account_keeps_cause():
    with pytest.raises(AccountNotFoundError) as exc_info:
        withdraw(make_accounts(), "Jan", 10)
    cause = exc_info.value.__cause__
    assert isinstance(cause, KeyError), (
        f"__cause__ błędu z withdraw(accounts, 'Jan', 10) powinno zwrócić KeyError, a zwróciło {cause!r}"
    )


@pytest.mark.parametrize("amount", ["10", None, True])
def test_withdraw_rejects_non_number_amount(amount):
    with pytest.raises(TypeError):
        withdraw(make_accounts(), "Ala", amount)


@pytest.mark.parametrize(
    ("source", "target", "amount", "expected"),
    [("Ala", "Ola", 30, (70.0, 80.0)), ("Ola", "Ewa", 50, (0.0, 50.0)), ("Ala", "Ewa", 0.5, (99.5, 0.5))],
)
def test_transfer(source, target, amount, expected):
    accounts = make_accounts()
    result = transfer(accounts, source, target, amount)
    call = f"transfer(accounts, {source!r}, {target!r}, {amount!r})"
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
    stored = (accounts[source], accounts[target])
    assert stored == pytest.approx(expected), (
        f"salda w accounts po {call} powinno zwrócić {expected!r}, a zwróciło {stored!r}"
    )


@pytest.mark.parametrize(
    ("source", "target", "amount", "error", "expected_message"),
    [
        ("Ala", "Jan", 10, AccountNotFoundError, "nie ma konta: 'Jan'"),  # pieniądze nie mogą zniknąć z Ala
        ("Jan", "Ala", 10, AccountNotFoundError, "nie ma konta: 'Jan'"),
        ("Ola", "Ala", 80, InsufficientFundsError, "brak środków: saldo 50.00, potrzeba 80.00"),
        ("Ala", "Ola", -1, InvalidAmountError, "kwota musi być dodatnia: -1"),
    ],
    ids=["no-target", "no-source", "too-little", "negative"],
)
def test_transfer_errors_change_nothing(source, target, amount, error, expected_message):
    accounts = make_accounts()
    call = f"transfer(accounts, {source!r}, {target!r}, {amount!r})"
    with pytest.raises(error) as exc_info:
        transfer(accounts, source, target, amount)
    check_message(exc_info.value, expected_message, call)
    assert accounts == make_accounts(), (
        f"accounts po nieudanym {call} powinno zwrócić {make_accounts()!r}, a zwróciło {accounts!r}"
    )


def test_transfer_to_same_account_raises_base_bank_error():
    accounts = make_accounts()
    with pytest.raises(BankError) as exc_info:
        transfer(accounts, "Ala", "Ala", 10)
    name = type(exc_info.value).__name__
    assert name == "BankError", (
        f"type(błąd).__name__ z transfer(accounts, 'Ala', 'Ala', 10) powinno zwrócić 'BankError', a zwróciło {name!r}"
    )
    check_message(exc_info.value, "przelew na to samo konto: 'Ala'", "transfer(accounts, 'Ala', 'Ala', 10)")
    assert accounts == make_accounts(), f"accounts powinno zwrócić {make_accounts()!r}, a zwróciło {accounts!r}"


@pytest.mark.parametrize(
    ("name", "amount", "expected"),
    [
        ("Ala", 30, "OK: saldo 70.00"),
        ("Ola", 50, "OK: saldo 0.00"),
        ("Ola", 80, "InsufficientFundsError: brak środków: saldo 50.00, potrzeba 80.00"),
        ("Ewa", 0.5, "InsufficientFundsError: brak środków: saldo 0.00, potrzeba 0.50"),
        ("Jan", 10, "AccountNotFoundError: nie ma konta: 'Jan'"),
        ("Ala", -5, "InvalidAmountError: kwota musi być dodatnia: -5"),
    ],
)
def test_try_withdraw(name, amount, expected):
    result = try_withdraw(make_accounts(), name, amount)
    assert result == expected, (
        f"try_withdraw(accounts, {name!r}, {amount!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("amount", ["10", None])
def test_try_withdraw_does_not_hide_type_errors(amount):
    # try_withdraw łapie tylko błędy banku — TypeError leci dalej.
    with pytest.raises(TypeError):
        try_withdraw(make_accounts(), "Ala", amount)
