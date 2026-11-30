## Podpowiedź 1

Zacznij od pomocniczej funkcji, która z jednego wiersza robi następny. Pod `[1, 3, 3, 1]` leży
`[1, 4, 6, 4, 1]`: jedynki na brzegach, a w środku sumy sąsiednich par — `1 + 3`, `3 + 3`,
`3 + 1`. Wiersz o długości `k` ma `k - 1` takich par.

## Podpowiedź 2

`pascal_row(n)` to `n` razy „następny wiersz”, zaczynając od `[1]`. `pascal_triangle(rows)`
robi to samo, ale po drodze dopisuje każdy wiersz do listy wyników. Przy `rows = 0` pętla
nie wykona się ani razu i zostanie pusta lista.

## Podpowiedź 3

```python
def next_row(row):
    middle = [... for i in range(len(row) - 1)]   # sumy par
    return [1] + middle + [1]


row = [1]            # wiersz 0
for _ in range(n):
    row = ...
```
