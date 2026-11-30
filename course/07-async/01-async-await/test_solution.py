import asyncio

import pytest

from solution import convert, wallet_value, wallet_value_sync

RATES = {"EUR": 4.25, "USD": 3.9, "GBP": 5.1, "CHF": 4.6}


def make_get_rate(asked):
    """Udawane API kantoru: chwilę czeka i zwraca kurs. W liście `asked` zapisuje, o co pytano."""

    async def get_rate(currency):
        asked.append(currency)
        await asyncio.sleep(0.001)  # „sieć” odpowiada po 1 ms
        return RATES[currency]  # nieznana waluta -> KeyError

    return get_rate


@pytest.mark.parametrize(
    ("amount", "currency", "expected"),
    [
        (100, "EUR", 425.0),
        (12.5, "USD", 48.75),
        (3, "GBP", 15.3),
        (19.99, "CHF", 91.95),  # 91.954 po zaokrągleniu
        (7.77, "EUR", 33.02),  # 33.0225 po zaokrągleniu
        (0, "EUR", 0.0),
    ],
)
def test_convert(amount, currency, expected):
    result = asyncio.run(convert(amount, currency, make_get_rate([])))
    assert result == pytest.approx(expected), (
        f"convert({amount!r}, {currency!r}, get_rate) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_convert_asks_for_rate_once():
    asked = []
    asyncio.run(convert(10, "USD", make_get_rate(asked)))
    expected = ["USD"]
    assert asked == expected, (
        f"convert(10, 'USD', get_rate) — zapytania o kurs powinno zwrócić {expected!r}, a zwróciło {asked!r}"
    )


@pytest.mark.parametrize("amount", [50, 12.5])
def test_convert_pln_does_not_ask_for_rate(amount):
    asked = []
    result = asyncio.run(convert(amount, "PLN", make_get_rate(asked)))
    assert result == amount, f"convert({amount!r}, 'PLN', get_rate) powinno zwrócić {amount!r}, a zwróciło {result!r}"
    assert asked == [], f"convert({amount!r}, 'PLN', get_rate) — zapytania o kurs powinno zwrócić [], a zwróciło {asked!r}"


@pytest.mark.parametrize("amount", ["100", None, [100]])
def test_convert_rejects_non_numbers(amount):
    asked = []
    with pytest.raises(TypeError):
        asyncio.run(convert(amount, "EUR", make_get_rate(asked)))
    # Dane sprawdzamy, zanim zapytamy kantor.
    assert asked == [], f"convert({amount!r}, 'EUR', get_rate) — zapytania o kurs powinno zwrócić [], a zwróciło {asked!r}"


@pytest.mark.parametrize("amount", [-1, -0.01])
def test_convert_rejects_negative_amount(amount):
    asked = []
    with pytest.raises(ValueError):
        asyncio.run(convert(amount, "EUR", make_get_rate(asked)))
    assert asked == [], f"convert({amount!r}, 'EUR', get_rate) — zapytania o kurs powinno zwrócić [], a zwróciło {asked!r}"


def test_convert_unknown_currency_raises_key_error():
    # KeyError zgłasza get_rate — wyjątek przechodzi przez await jak przez zwykłe wywołanie.
    with pytest.raises(KeyError):
        asyncio.run(convert(10, "XYZ", make_get_rate([])))


@pytest.mark.parametrize(
    ("wallet", "expected"),
    [
        ({"EUR": 100, "USD": 10}, 464.0),
        ({"PLN": 20, "EUR": 2}, 28.5),
        ({"GBP": 3, "CHF": 19.99, "PLN": 0.5}, 107.75),
        ({"PLN": 12.5}, 12.5),
        ({}, 0.0),  # pusty portfel
    ],
)
def test_wallet_value(wallet, expected):
    result = asyncio.run(wallet_value(wallet, make_get_rate([])))
    assert result == pytest.approx(expected), (
        f"wallet_value({wallet!r}, get_rate) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_wallet_value_asks_in_wallet_order():
    wallet = {"USD": 1, "PLN": 5, "EUR": 2, "GBP": 3}
    asked = []
    asyncio.run(wallet_value(wallet, make_get_rate(asked)))
    expected = ["USD", "EUR", "GBP"]  # o złotówki nie pytamy
    assert asked == expected, (
        f"wallet_value({wallet!r}, get_rate) — zapytania o kurs powinno zwrócić {expected!r}, a zwróciło {asked!r}"
    )


@pytest.mark.parametrize("wallet", [None, [("EUR", 10)], "EUR"])
def test_wallet_value_rejects_non_dict(wallet):
    with pytest.raises(TypeError):
        asyncio.run(wallet_value(wallet, make_get_rate([])))


@pytest.mark.parametrize(
    ("wallet", "error"),
    [
        ({"EUR": -5}, ValueError),  # ujemna kwota — błąd z convert
        ({"EUR": "10"}, TypeError),  # kwota jako napis
        ({"USD": 1, "XYZ": 1}, KeyError),  # nieznana waluta — błąd z get_rate
    ],
)
def test_wallet_value_propagates_errors(wallet, error):
    with pytest.raises(error):
        asyncio.run(wallet_value(wallet, make_get_rate([])))


@pytest.mark.parametrize(
    ("wallet", "expected"),
    [
        ({"EUR": 100, "USD": 10}, 464.0),
        ({"USD": 1, "PLN": 5, "EUR": 2, "GBP": 3}, 32.7),
        ({}, 0.0),
    ],
)
def test_wallet_value_sync(wallet, expected):
    # Zwykłe wywołanie, bez asyncio.run po stronie testu — to zadanie wallet_value_sync.
    result = wallet_value_sync(wallet, make_get_rate([]))
    assert result == pytest.approx(expected), (
        f"wallet_value_sync({wallet!r}, get_rate) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_wallet_value_sync_propagates_errors():
    with pytest.raises(TypeError):
        wallet_value_sync(None, make_get_rate([]))
