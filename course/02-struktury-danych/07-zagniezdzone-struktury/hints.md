## Podpowiedź 1

W `order_total` przejdź pętlą po `order["items"]` — każdy element to słownik jednej pozycji.
Akumulator zacznij od `0.0`, a do niego dodawaj `item["price"] * item["qty"]`. Ilość sprawdź przed
dodaniem. Nie używaj `get` dla `"items"` — zadanie wymaga `KeyError`, gdy tego klucza brakuje.

## Podpowiedź 2

`totals_by_customer` to wzorzec zliczania z lekcji o słownikach, tylko zamiast `+ 1` dodajesz
`order_total(order)`: `totals[customer] = totals.get(customer, 0.0) + ...`. Dzięki `get` także klient
z pustym zamówieniem dostaje swój klucz (z wartością `0.0`).

## Podpowiedź 3

W `customers_by_product` potrzebujesz pętli w pętli: po zamówieniach i po pozycjach jednego zamówienia.
Grupuj w słowniku `produkt -> zbiór klientów` (przy pierwszym spotkaniu produktu utwórz `set()`,
potem `add(order["customer"])`). Na końcu zamień każdy zbiór na posortowaną listę, np. dict
comprehension z `sorted(...)`.
