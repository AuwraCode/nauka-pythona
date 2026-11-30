import pytest

from solution import Cart, PercentDiscount, Product


class MinusTen:
    """Rabat napisany w testach: odejmuje 10 zł. Cart ma działać z każdym obiektem, który ma apply()."""

    def apply(self, amount):
        return amount - 10


def filled_cart(items, discount=None):
    """Koszyk z produktami podanymi jako krotki (nazwa, cena, sztuki)."""
    cart = Cart(discount)
    for name, price, quantity in items:
        cart.add(Product(name, price), quantity)
    return cart


def adds(items):
    """Tekst wywołań cart.add(...) do komunikatów."""
    return "".join(f"; cart.add(Product({name!r}, {price!r}), {quantity!r})" for name, price, quantity in items)


BREAD_AND_MILK = [("Chleb", 4.5, 2), ("Mleko", 3.29, 1)]  # razem 12.29


def test_product_stores_attributes():
    product = Product("Chleb", 4.5)
    result = (product.name, product.price)
    expected = ("Chleb", 4.5)
    assert result == expected, f"p = Product('Chleb', 4.5); (p.name, p.price) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_free_product_is_allowed():
    result = Product("Gratis", 0).price
    assert result == 0, f"Product('Gratis', 0).price powinno zwrócić 0, a zwróciło {result!r}"


@pytest.mark.parametrize("price", [-1, -0.01])
def test_product_rejects_negative_price(price):
    with pytest.raises(ValueError):
        Product("Chleb", price)


@pytest.mark.parametrize("price", ["4.50", None, [4.5]])
def test_product_rejects_non_number_price(price):
    with pytest.raises(TypeError):
        Product("Chleb", price)


@pytest.mark.parametrize(
    ("percent", "amount", "expected"),
    [
        (20, 50, 40.0),
        (15, 80, 68.0),
        (0, 80, 80.0),  # granica: bez rabatu
        (100, 80, 0.0),  # granica: za darmo
        (12.5, 200, 175.0),
    ],
)
def test_percent_discount_apply(percent, amount, expected):
    discount = PercentDiscount(percent)
    result = discount.apply(amount)
    call = f"PercentDiscount({percent!r}).apply({amount!r})"
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
    result = discount.percent
    call = f"PercentDiscount({percent!r}).percent"
    assert result == percent, f"{call} powinno zwrócić {percent!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("percent", [-1, 100.5, 150])
def test_percent_discount_rejects_out_of_range(percent):
    with pytest.raises(ValueError):
        PercentDiscount(percent)


@pytest.mark.parametrize("percent", ["20", None])
def test_percent_discount_rejects_non_number(percent):
    with pytest.raises(TypeError):
        PercentDiscount(percent)


def test_empty_cart():
    cart = Cart()
    result = (len(cart), cart.total(), cart.discount)
    expected = (0, 0, None)
    call = "cart = Cart(); (len(cart), cart.total(), cart.discount)"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_len_counts_pieces():
    cart = filled_cart(BREAD_AND_MILK)
    result = len(cart)
    call = f"cart = Cart(){adds(BREAD_AND_MILK)}; len(cart)"
    assert result == 3, f"{call} powinno zwrócić 3, a zwróciło {result!r}"


def test_add_uses_one_piece_by_default():
    cart = Cart()
    cart.add(Product("Chleb", 4.5))
    result = cart.quantity_of("Chleb")
    call = "cart = Cart(); cart.add(Product('Chleb', 4.5)); cart.quantity_of('Chleb')"
    assert result == 1, f"{call} powinno zwrócić 1, a zwróciło {result!r}"


def test_adding_same_product_again_increases_quantity():
    cart = Cart()
    cart.add(Product("Chleb", 4.5))
    cart.add(Product("Chleb", 4.5), 2)
    setup = "cart = Cart(); cart.add(Product('Chleb', 4.5)); cart.add(Product('Chleb', 4.5), 2)"
    result = cart.quantity_of("Chleb")
    assert result == 3, f"{setup}; cart.quantity_of('Chleb') powinno zwrócić 3, a zwróciło {result!r}"
    result = cart.total()
    assert result == pytest.approx(13.5), f"{setup}; cart.total() powinno zwrócić 13.5, a zwróciło {result!r}"


@pytest.mark.parametrize("name", ["Masło", "chleb", ""])  # wielkość liter ma znaczenie
def test_quantity_of_missing_product_is_zero(name):
    cart = filled_cart(BREAD_AND_MILK)
    result = cart.quantity_of(name)
    call = f"cart = Cart(){adds(BREAD_AND_MILK)}; cart.quantity_of({name!r})"
    assert result == 0, f"{call} powinno zwrócić 0, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("items", "expected"),
    [
        ([("Chleb", 4.5, 2)], 9.0),
        (BREAD_AND_MILK, 12.29),
        ([("Woda", 1.99, 6), ("Gratis", 0, 1)], 11.94),
        ([("Kawa", 24.99, 3), ("Cukier", 3.49, 2)], 81.95),
    ],
)
def test_total(items, expected):
    result = filled_cart(items).total()
    call = f"cart = Cart(){adds(items)}; cart.total()"
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_remove_deletes_all_pieces():
    cart = filled_cart(BREAD_AND_MILK)
    cart.remove("Chleb")
    setup = f"cart = Cart(){adds(BREAD_AND_MILK)}; cart.remove('Chleb')"
    result = (cart.quantity_of("Chleb"), len(cart))
    expected = (0, 1)
    assert result == expected, (
        f"{setup}; (cart.quantity_of('Chleb'), len(cart)) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )
    result = cart.total()
    assert result == pytest.approx(3.29), f"{setup}; cart.total() powinno zwrócić 3.29, a zwróciło {result!r}"


@pytest.mark.parametrize("name", ["Masło", "chleb"])
def test_remove_missing_product_raises_key_error(name):
    cart = filled_cart(BREAD_AND_MILK)
    with pytest.raises(KeyError):
        cart.remove(name)


def test_remove_from_empty_cart_raises_key_error():
    with pytest.raises(KeyError):
        Cart().remove("Chleb")


@pytest.mark.parametrize("item", ["Chleb", None, ("Chleb", 4.5)])
def test_add_rejects_non_product(item):
    with pytest.raises(TypeError):
        Cart().add(item)


@pytest.mark.parametrize("quantity", [0, -2])
def test_add_rejects_quantity_below_one(quantity):
    cart = Cart()
    with pytest.raises(ValueError):
        cart.add(Product("Chleb", 4.5), quantity)
    result = len(cart)
    call = f"cart = Cart(); cart.add(Product('Chleb', 4.5), {quantity!r}) → ValueError; len(cart)"
    assert result == 0, f"{call} powinno zwrócić 0, a zwróciło {result!r}"


@pytest.mark.parametrize("quantity", [1.5, 2.0, "2", None])
def test_add_rejects_non_int_quantity(quantity):
    with pytest.raises(TypeError):
        Cart().add(Product("Chleb", 4.5), quantity)


@pytest.mark.parametrize(
    ("percent", "expected"),
    [
        (10, 11.06),  # 11.061 po zaokrągleniu
        (25, 9.22),  # 9.2175 po zaokrągleniu
        (0, 12.29),
        (100, 0.0),
    ],
)
def test_total_with_percent_discount(percent, expected):
    cart = filled_cart(BREAD_AND_MILK, PercentDiscount(percent))
    result = cart.total()
    call = f"cart = Cart(PercentDiscount({percent!r})){adds(BREAD_AND_MILK)}; cart.total()"
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_total_works_with_any_discount_object():
    cart = filled_cart(BREAD_AND_MILK, MinusTen())
    result = cart.total()
    call = f"cart = Cart(MinusTen()){adds(BREAD_AND_MILK)}; cart.total()"
    assert result == pytest.approx(2.29), f"{call} powinno zwrócić 2.29, a zwróciło {result!r}"


def test_discount_can_be_swapped():
    cart = filled_cart(BREAD_AND_MILK)
    setup = f"cart = Cart(){adds(BREAD_AND_MILK)}"
    cart.discount = PercentDiscount(10)
    result = cart.total()
    call = f"{setup}; cart.discount = PercentDiscount(10); cart.total()"
    assert result == pytest.approx(11.06), f"{call} powinno zwrócić 11.06, a zwróciło {result!r}"
    cart.discount = None
    result = cart.total()
    call = f"{setup}; cart.discount = PercentDiscount(10); cart.discount = None; cart.total()"
    assert result == pytest.approx(12.29), f"{call} powinno zwrócić 12.29, a zwróciło {result!r}"


def test_carts_do_not_share_contents():
    first = Cart()
    second = Cart()
    first.add(Product("Chleb", 4.5))
    result = len(second)
    call = "a = Cart(); b = Cart(); a.add(Product('Chleb', 4.5)); len(b)"
    assert result == 0, f"{call} powinno zwrócić 0, a zwróciło {result!r}"
