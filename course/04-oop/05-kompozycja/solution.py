# Rozwiązanie wzorcowe — koszyk z rabatem.


def _check_number(value, what):
    if not isinstance(value, (int, float)):
        raise TypeError(f"{what} musi być liczbą, a jest typu {type(value).__name__}")


class Product:
    """Produkt: nazwa i cena."""

    def __init__(self, name, price):
        _check_number(price, "cena")
        if price < 0:
            raise ValueError("cena nie może być ujemna")
        self.name = name
        self.price = price


class PercentDiscount:
    """Rabat procentowy — wymienny składnik koszyka."""

    def __init__(self, percent):
        _check_number(percent, "percent")
        if not 0 <= percent <= 100:
            raise ValueError("rabat musi mieścić się w zakresie 0–100%")
        self.percent = percent

    def apply(self, amount):
        return amount * (100 - self.percent) / 100


class CartItem:
    """Pozycja koszyka: produkt i liczba sztuk — kolejny poziom kompozycji."""

    def __init__(self, product, quantity):
        self.product = product
        self.quantity = quantity

    def subtotal(self):
        return self.product.price * self.quantity


class Cart:
    """Koszyk: produkty z liczbą sztuk i opcjonalny rabat."""

    def __init__(self, discount=None):
        self.discount = discount  # dowolny obiekt z metodą apply(amount) albo None
        self._items = {}  # nazwa produktu -> CartItem; osobny słownik dla każdego koszyka

    def add(self, product, quantity=1):
        # Najpierw wszystkie sprawdzenia — nieudane dodanie nie może niczego zmienić.
        if not isinstance(product, Product):
            raise TypeError(f"do koszyka można dodać tylko Product, a nie {type(product).__name__}")
        if not isinstance(quantity, int):
            raise TypeError(f"quantity musi być typu int, a jest typu {type(quantity).__name__}")
        if quantity < 1:
            raise ValueError("quantity musi wynosić co najmniej 1")
        if product.name in self._items:
            self._items[product.name].quantity += quantity
        else:
            self._items[product.name] = CartItem(product, quantity)

    def remove(self, name):
        del self._items[name]  # brak nazwy -> KeyError zgłoszony przez słownik

    def quantity_of(self, name):
        if name not in self._items:
            return 0
        return self._items[name].quantity

    def __len__(self):
        return sum(item.quantity for item in self._items.values())

    def total(self):
        amount = sum(item.subtotal() for item in self._items.values())
        if self.discount is not None:
            amount = self.discount.apply(amount)  # delegacja — bez sprawdzania klasy rabatu
        return round(amount, 2)
