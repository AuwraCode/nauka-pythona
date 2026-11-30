## Podpowiedź 1

Każdą funkcję zacznij od sprawdzenia typów: `if not isinstance(items, list): raise TypeError(...)`.
W `rotate` i `chunk` wystarczą wycinki — one same tworzą nowe listy, więc lista wejściowa jest
bezpieczna. W `move_item` najpierw zrób kopię (`items.copy()`) i dopiero na niej wywołuj `pop`
i `insert`. Tylko `remove_all` pracuje bezpośrednio na `items`.

## Podpowiedź 2

W `rotate` zamień `k` na liczbę z zakresu `0`…`len(items) - 1` przez `k % len(items)` — ale dopiero
po obsłużeniu pustej listy. Potem nowa lista to „wszystko od indeksu `k`” sklejone z „wszystkim
przed indeksem `k`”. W `chunk` przejdź pętlą po `range(0, len(items), size)` — każda wartość to
początek kolejnego kawałka, a kawałek wytniesz przez `items[start:start + size]`.

## Podpowiedź 3

W `move_item` sprawdź oba indeksy warunkiem `0 <= index < len(items)`, a potem:
`value = result.pop(source)` i `result.insert(target, value)`. W `remove_all` nie usuwaj elementów
w pętli `for` po tej samej liście. Prościej: dopóki `value in items`, wywołuj `items.remove(value)`
i zwiększaj licznik.
