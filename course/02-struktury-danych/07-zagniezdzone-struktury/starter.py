# Zagnieżdżone struktury danych — uzupełnij funkcje oznaczone TODO.
# Zamówienie to słownik z kluczami "id", "customer" i "items"; każda pozycja w "items"
# to słownik z kluczami "product", "price" i "qty".


def order_total(order):
    """Zwraca wartość zamówienia: suma price * qty wszystkich pozycji (puste zamówienie -> 0.0).

    ValueError, jeśli któraś pozycja ma qty < 1; TypeError, jeśli order nie jest słownikiem.
    """
    # TODO
    pass


def totals_by_customer(orders):
    """Zwraca słownik: klient -> łączna wartość jego zamówień.

    TypeError, jeśli orders nie jest listą.
    """
    # TODO: wykorzystaj order_total
    pass


def customers_by_product(orders):
    """Zwraca słownik: produkt -> posortowana lista klientów (bez powtórzeń), którzy go kupili.

    TypeError, jeśli orders nie jest listą.
    """
    # TODO
    pass
