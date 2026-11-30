## Podpowiedź 1

Na ostatni stopień wchodzisz albo z przedostatniego (krok o 1), albo ze stopnia o dwa niżej
(krok o 2). Jeśli znasz liczbę sposobów dla `n - 1` i dla `n - 2` stopni, to ile jest sposobów
dla `n`?

## Podpowiedź 2

Licz od dołu: dla 0 i dla 1 stopnia jest po jednym sposobie. Każdy kolejny wynik to suma dwóch
poprzednich. Nie potrzebujesz listy — wystarczą dwie zmienne przesuwane w pętli `for`.

## Podpowiedź 3

```python
previous, current = 1, 1      # sposoby dla 0 i dla 1 stopnia
for _ in range(n - 1):
    previous, current = current, ...   # co jest nowym wynikiem?
```
