## Podpowiedź 1

`OPERATIONS` to zwykły słownik: klucz to napis z operacją, a wartość — funkcja dwóch argumentów,
np. `"+": lambda a, b: a + b`. Do `"max"` i `"min"` nie potrzebujesz lambdy — wbudowane `max` i `min`
już przyjmują dwie liczby. W `apply_operation` sprawdź typy, wyjmij funkcję przez `OPERATIONS.get(op)`
i — jeśli to nie `None` — wywołaj ją z `a` i `b`.

## Podpowiedź 2

W `sort_words` klucz sortowania może być krotką: pierwsze kryterium to długość, drugie — słowo
małymi literami. Żeby dłuższe słowa były pierwsze, a alfabet nadal rosnąco, odwróć tylko długość
minusem zamiast używać `reverse=True`. Typ elementów sprawdź w pętli przed sortowaniem.

## Podpowiedź 3

W `filter_map` najpierw `callable(predicate)` i `callable(transform)`, potem
`list(map(transform, filter(predicate, items)))`. `pipeline` to fabryka z lekcji o domknięciach:
sprawdź każdy element `funcs`, zdefiniuj w środku `run(value)`, które w pętli robi
`value = func(value)`, i zwróć `run` bez nawiasów.
