import copy

import pytest

from solution import customers_by_product, order_total, totals_by_customer

# Zamówienia z treści zadania — w komunikatach testów występują jako `orders`.
ORDERS = [
    {
        "id": 1,
        "customer": "ala",
        "items": [
            {"product": "kawa", "price": 25.0, "qty": 2},
            {"product": "herbata", "price": 12.5, "qty": 1},
        ],
    },
    {"id": 2, "customer": "bartek", "items": [{"product": "kawa", "price": 24.0, "qty": 1}]},
    {"id": 3, "customer": "ala", "items": []},
    {
        "id": 4,
        "customer": "celina",
        "items": [
            {"product": "herbata", "price": 12.5, "qty": 2},
            {"product": "ciastka", "price": 8.99, "qty": 3},
        ],
    },
    {"id": 5, "customer": "bartek", "items": [{"product": "kawa", "price": 24.0, "qty": 2}]},
]


def orders():
    return copy.deepcopy(ORDERS)  # świeża kopia dla każdego testu


@pytest.mark.parametrize(
    ("index", "expected"),
    [
        (0, 62.5),  # 25.0 · 2 + 12.5 · 1
        (1, 24.0),
        (2, 0.0),  # zamówienie bez pozycji
        (3, 51.97),  # 12.5 · 2 + 8.99 · 3
        (4, 48.0),
    ],
)
def test_order_total(index, expected):
    call = f"order_total(orders[{index}])"
    result = order_total(orders()[index])
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_order_total_float_prices():
    order = {"id": 9, "customer": "x", "items": [{"product": "guma", "price": 0.1, "qty": 3}]}
    expected = 0.3
    result = order_total(order)
    assert result == pytest.approx(expected), f"order_total({order!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_order_total_leaves_order_unchanged():
    order = orders()[0]
    order_total(order)
    assert order == ORDERS[0], f"order_total nie może zmieniać zamówienia, a zmieniło je na {order!r}"


@pytest.mark.parametrize("qty", [0, -1])
def test_order_total_rejects_quantity_below_one(qty):
    order = {"id": 9, "customer": "x", "items": [{"product": "kawa", "price": 25.0, "qty": qty}]}
    with pytest.raises(ValueError):
        order_total(order)


@pytest.mark.parametrize(
    "order",
    [
        {"id": 9, "customer": "x"},  # brak "items"
        {"id": 9, "customer": "x", "items": [{"product": "kawa", "qty": 1}]},  # pozycja bez "price"
    ],
)
def test_order_total_missing_key(order):
    with pytest.raises(KeyError):
        order_total(order)


@pytest.mark.parametrize("order", [None, "zamówienie", [{"id": 1, "items": []}]])
def test_order_total_rejects_non_dict(order):
    with pytest.raises(TypeError):
        order_total(order)


def test_totals_by_customer():
    expected = {"ala": 62.5, "bartek": 72.0, "celina": 51.97}
    result = totals_by_customer(orders())
    assert result == pytest.approx(expected), f"totals_by_customer(orders) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        ([{"id": 7, "customer": "darek", "items": []}], {"darek": 0.0}),  # klient z samym pustym zamówieniem
        (
            [
                {"id": 1, "customer": "ola", "items": [{"product": "kawa", "price": 10.0, "qty": 1}]},
                {"id": 2, "customer": "ola", "items": [{"product": "kawa", "price": 10.0, "qty": 2}]},
            ],
            {"ola": 30.0},  # dwa zamówienia jednego klienta
        ),
        ([], {}),  # brak zamówień
    ],
)
def test_totals_by_customer_edge_cases(data, expected):
    call = f"totals_by_customer({data!r})"
    result = totals_by_customer(data)
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_totals_by_customer_leaves_orders_unchanged():
    data = orders()
    totals_by_customer(data)
    assert data == ORDERS, f"totals_by_customer nie może zmieniać listy zamówień, a zmieniło ją na {data!r}"


def test_totals_by_customer_rejects_invalid_quantity():
    data = [{"id": 1, "customer": "ola", "items": [{"product": "kawa", "price": 10.0, "qty": 0}]}]
    with pytest.raises(ValueError):
        totals_by_customer(data)


@pytest.mark.parametrize("data", [None, ORDERS[0], "zamówienia"])
def test_totals_by_customer_rejects_non_list(data):
    with pytest.raises(TypeError):
        totals_by_customer(data)


def test_customers_by_product():
    expected = {"kawa": ["ala", "bartek"], "herbata": ["ala", "celina"], "ciastka": ["celina"]}
    result = customers_by_product(orders())
    assert result == expected, f"customers_by_product(orders) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        (
            [
                {"id": 1, "customer": "zenon", "items": [{"product": "kawa", "price": 10.0, "qty": 1}]},
                {"id": 2, "customer": "adam", "items": [{"product": "kawa", "price": 10.0, "qty": 1}]},
                {"id": 3, "customer": "marta", "items": [{"product": "kawa", "price": 9.0, "qty": 4}]},
            ],
            {"kawa": ["adam", "marta", "zenon"]},  # klienci alfabetycznie, nie w kolejności zamówień
        ),
        (
            [
                {"id": 1, "customer": "ola", "items": [{"product": "kawa", "price": 10.0, "qty": 1}]},
                {"id": 2, "customer": "ola", "items": [{"product": "kawa", "price": 10.0, "qty": 2}]},
            ],
            {"kawa": ["ola"]},  # ten sam klient dwa razy — w wyniku raz
        ),
        ([{"id": 7, "customer": "darek", "items": []}], {}),  # same puste zamówienia
        ([], {}),
    ],
)
def test_customers_by_product_edge_cases(data, expected):
    call = f"customers_by_product({data!r})"
    result = customers_by_product(data)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_customers_by_product_leaves_orders_unchanged():
    data = orders()
    customers_by_product(data)
    assert data == ORDERS, f"customers_by_product nie może zmieniać listy zamówień, a zmieniło ją na {data!r}"


@pytest.mark.parametrize("data", [None, ORDERS[0], "zamówienia"])
def test_customers_by_product_rejects_non_list(data):
    with pytest.raises(TypeError):
        customers_by_product(data)
