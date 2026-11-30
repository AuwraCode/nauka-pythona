# Koszyk z rabatem — uzupełnij klasy oznaczone TODO.


class Product:
    """Produkt: nazwa i cena."""

    def __init__(self, name, price):
        """Product("Chleb", 4.5). TypeError dla ceny, która nie jest liczbą; ValueError dla ujemnej."""
        # TODO
        pass


class PercentDiscount:
    """Rabat procentowy."""

    def __init__(self, percent):
        """PercentDiscount(20). TypeError dla nie-liczby; ValueError spoza zakresu 0–100."""
        # TODO
        pass

    def apply(self, amount):
        """Kwota po rabacie: PercentDiscount(20).apply(50) -> 40.0."""
        # TODO
        pass


class Cart:
    """Koszyk: produkty z liczbą sztuk i opcjonalny rabat."""

    def __init__(self, discount=None):
        """Cart() albo Cart(PercentDiscount(10))."""
        # TODO: zapisz discount i przygotuj pustą zawartość koszyka
        pass

    def add(self, product, quantity=1):
        """Dodaje quantity sztuk produktu (ten sam produkt — po nazwie — tylko zwiększa liczbę sztuk).

        TypeError dla nie-Product i dla quantity, które nie jest int; ValueError dla quantity < 1.
        """
        # TODO
        pass

    def remove(self, name):
        """Usuwa produkt o podanej nazwie (wszystkie sztuki). KeyError, gdy go nie ma."""
        # TODO
        pass

    def quantity_of(self, name):
        """Liczba sztuk produktu o podanej nazwie; 0, gdy nie ma go w koszyku."""
        # TODO
        pass

    def __len__(self):
        """Łączna liczba sztuk w koszyku."""
        # TODO
        pass

    def total(self):
        """Suma cena × sztuki, po rabacie (jeśli jest), zaokrąglona do 2 miejsc: pusty koszyk -> 0."""
        # TODO
        pass
