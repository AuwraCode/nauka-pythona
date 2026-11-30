## Podpowiedź 1

Przejdź po wszystkich polach mapy, wiersz po wierszu. Ląd, który nie należy jeszcze do żadnej
znanej wyspy, to początek nowej wyspy: „zalej” ją całą, oznaczając każde jej pole jako odwiedzone,
i policz jej pola. Odwiedzone pola trzymaj w zbiorze krotek `(wiersz, kolumna)`. Obie funkcje
potrzebują tego samego, więc napisz funkcję pomocniczą, która zwraca listę wielkości wszystkich wysp.

## Podpowiedź 2

Zalewanie zrób przeszukiwaniem wszerz (BFS) z kolejką `deque` z modułu `collections`: włóż pierwsze
pole do kolejki i oznacz je jako odwiedzone, a potem — dopóki kolejka nie jest pusta — wyjmuj pole
(`popleft`) i wkładaj do kolejki te sąsiednie pola, które są lądem i nie były jeszcze odwiedzone.
Oznaczaj pole jako odwiedzone w chwili **wkładania** do kolejki, a nie wyjmowania — inaczej to samo
pole trafi do niej kilka razy. Sąsiedzi pola `(r, c)` to `(r - 1, c)`, `(r + 1, c)`, `(r, c - 1)`
i `(r, c + 1)` — o ile mieszczą się na mapie.

## Podpowiedź 3

```python
def island_sizes(grid):
    rows = len(grid)
    cols = len(grid[0]) if grid else 0
    visited, sizes = set(), []
    for row in range(rows):
        for col in range(cols):
            if grid[row][col] == "#" and (row, col) not in visited:
                visited.add((row, col))
                queue = deque([(row, col)])
                size = 0
                while queue:
                    r, c = queue.popleft()
                    size += 1
                    for nr, nc in ...:   # cztery sąsiednie pola
                        ...
                sizes.append(size)
    return sizes
```
