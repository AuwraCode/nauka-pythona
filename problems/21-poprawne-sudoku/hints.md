## Podpowiedź 1

Kwadraty 3 × 3 ponumeruj od 0 do 8, czytając wierszami — pole `(row, col)` leży w kwadracie
`(row // 3) * 3 + col // 3`. Wtedy wiersze, kolumny i kwadraty obsłużysz tak samo: każda z tych
27 grup może zawierać każdą cyfrę najwyżej raz.

```text
              col // 3 = 0  col // 3 = 1  col // 3 = 2
row // 3 = 0       0             1             2
row // 3 = 1       3             4             5
row // 3 = 2       6             7             8
```

## Podpowiedź 2

`is_valid_sudoku`: przygotuj po 9 zbiorów dla wierszy, kolumn i kwadratów
(`[set() for _ in range(9)]`) i idź po wszystkich polach. Cyfra, która już jest w zbiorze swojego
wiersza, kolumny albo kwadratu, oznacza powtórzenie.

`conflicts`: samo „już było” nie wystarczy, bo do wyniku trafia także **pierwsze** wystąpienie
powtórzonej cyfry. Zbierz w `defaultdict(list)` pola osobno dla każdej grupy i cyfry — na przykład
pod kluczem `("wiersz", 2, "7")` — a potem weź pola z tych list, które mają co najmniej dwa
elementy. Jedno pole może brać udział w kilku powtórzeniach, więc zbieraj je w zbiorze i na koniec
posortuj.

## Podpowiedź 3

```python
groups = defaultdict(list)
for row in range(9):
    for col in range(9):
        digit = board[row][col]
        if digit != ".":
            groups[("wiersz", row, digit)].append((row, col))
            groups[("kolumna", col, digit)].append(...)
            groups[("kwadrat", ..., digit)].append(...)
bad = set()
for cells in groups.values():
    ...
return sorted(bad)
```
