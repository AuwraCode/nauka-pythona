# Rozwiązanie wzorcowe — zagnieżdżone struktury danych.


def order_total(order):
    """Zwraca wartość zamówienia: suma price * qty wszystkich pozycji."""
    if not isinstance(order, dict):
        raise TypeError(f"order musi być słownikiem, a jest typu {type(order).__name__}")
    total = 0.0
    for item in order["items"]:  # brak klucza "items" (albo "price", "qty") -> KeyError
        if item["qty"] < 1:
            raise ValueError(f"ilość produktu {item['product']!r} musi być co najmniej 1")
        total += item["price"] * item["qty"]
    return total


def totals_by_customer(orders):
    """Zwraca słownik: klient -> łączna wartość jego zamówień."""
    if not isinstance(orders, list):
        raise TypeError(f"orders musi być listą, a jest typu {type(orders).__name__}")
    totals = {}
    for order in orders:
        customer = order["customer"]
        # get(customer, 0.0) — pierwsze zamówienie klienta zaczyna od zera (także puste zamówienie)
        totals[customer] = totals.get(customer, 0.0) + order_total(order)
    return totals


def customers_by_product(orders):
    """Zwraca słownik: produkt -> posortowana lista klientów (bez powtórzeń), którzy go kupili."""
    if not isinstance(orders, list):
        raise TypeError(f"orders musi być listą, a jest typu {type(orders).__name__}")
    buyers = {}  # produkt -> zbiór klientów; zbiór sam usuwa powtórzenia
    for order in orders:
        for item in order["items"]:
            product = item["product"]
            if product not in buyers:
                buyers[product] = set()
            buyers[product].add(order["customer"])
    # Na koniec zbiory zamieniamy na posortowane listy — zbiór nie ma ustalonej kolejności.
    return {product: sorted(customers) for product, customers in buyers.items()}
