## Podpowiedź 1

`Product` i `PercentDiscount` to krótkie klasy z walidacją w `__init__` — jak w poprzednich lekcjach.
`apply(amount)` liczy `amount * (100 - percent) / 100`. W `Cart.__init__` zapisz `self.discount = discount`
i utwórz pusty pojemnik na zawartość — w `__init__`, a nie w ciele klasy.

## Podpowiedź 2

Zawartość koszyka najwygodniej trzymać w słowniku: kluczem jest nazwa produktu, a wartością coś, co pamięta
produkt i liczbę sztuk (np. lista `[product, quantity]` albo mała klasa pomocnicza). Wtedy `add` sprawdza
`product.name in self._items`, `remove` to po prostu `del self._items[name]` (brak klucza → `KeyError` sam),
a `quantity_of` zwraca `0`, gdy nazwy nie ma w słowniku. W `add` najpierw wszystkie sprawdzenia, potem zmiany.

## Podpowiedź 3

W `total()` zsumuj `cena * liczba sztuk` w pętli po wartościach słownika. Potem
`if self.discount is not None: amount = self.discount.apply(amount)` — nie sprawdzaj, jakiej klasy jest
rabat, po prostu wywołaj jego `apply`. Na końcu zwróć `round(amount, 2)`. `__len__` to suma liczby sztuk.
