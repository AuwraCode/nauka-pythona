## Podpowiedź 1

Nad `area` i `perimeter` w klasie `Shape` dopisz `@abstractmethod` — ciało może zostać samym docstringiem.
`describe()` to zwykła metoda: wywołuje `self.area()` i `self.perimeter()` (każda podklasa poda swoje),
a nazwę klasy bierze z `type(self).__name__`. Liczby sformatujesz jako `{wartość:.2f}`.

## Podpowiedź 2

Walidację wymiarów wydziel do funkcji pomocniczej, np. `_check_dimension(value, name)`: najpierw
`isinstance(value, (int, float))` → `TypeError`, potem `value <= 0` → `ValueError`. Wywołaj ją w `__init__`
koła i prostokąta. `Square.__init__` to jedna linijka: `super().__init__(side, side)` — walidację i obie
metody dostaje od `Rectangle`.

## Podpowiedź 3

Protokół: `@runtime_checkable` nad `class HasArea(Protocol):`, a w środku `def area(self) -> float: ...`.
W `total_area` przejdź pętlą po elementach: jeśli `not isinstance(item, HasArea)`, zgłoś `TypeError`,
w przeciwnym razie dodaj `item.area()` do akumulatora zaczynającego się od `0`.
