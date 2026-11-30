## Podpowiedź 1

Każda z funkcji ma ten sam szkielet: sprawdź argumenty, utwórz zmienne ze stanem, zdefiniuj
w środku funkcję (albo dwie), która z nich korzysta, i zwróć ją **bez nawiasów**. W `make_counter`
wewnętrzna funkcja przypisuje nową wartość (`value += step`), więc potrzebuje `nonlocal value`.
W `make_running_average` pamiętaj o dwóch zmiennych: sumie i liczbie pomiarów (`nonlocal total, count`).

## Podpowiedź 2

W `add` z `make_running_average` najpierw sprawdź typ, a dopiero potem zmieniaj sumę i licznik —
wtedy zły argument niczego nie zepsuje. W `make_history` lista jest wspólna dla `add` i `get`;
`items.append(...)` i `items.pop(0)` zmieniają listę, więc nie potrzebują `nonlocal`. `get` niech
zwraca `list(items)` — kopię, a nie samą listę.

## Podpowiedź 3

W `make_multipliers` nie definiuj funkcji bezpośrednio w pętli po `i` — wszystkie zobaczyłyby
ostatnią wartość `i`. Napisz w środku pomocniczą fabrykę `make_multiplier(factor)`, która zwraca
`multiply(x)`, i zbuduj listę: `[make_multiplier(i) for i in range(n)]`. Alternatywa to parametr
z wartością domyślną, `def multiply(x, factor=i):`, liczoną w chwili wykonania `def`.
