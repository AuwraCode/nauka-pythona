# Wyspy na mapie

Mapa archipelagu to lista napisów tej samej długości: każdy napis to jeden wiersz mapy, `#` oznacza
ląd, a `.` — wodę. Wyspa to grupa pól lądu połączonych bokami: sąsiadami pola są pola wyżej, niżej,
na lewo i na prawo, a pola stykające się tylko rogami (po skosie) nie są połączone. Wszystko poza
mapą to woda.

Napisz dwie funkcje: `count_islands(grid)` zwraca liczbę wysp na mapie `grid`, a
`largest_island(grid)` — liczbę pól największej z nich. Pusta mapa (`[]`) i mapa bez lądu nie mają
żadnej wyspy, więc obie funkcje zwracają wtedy `0`.

## Przykłady

```python
sea = [
    "##..#",
    "#...#",
    "..#..",
    "....#",
]
count_islands(sea)               # → 4
largest_island(sea)              # → 3  (lewy górny róg)
count_islands(["#.", ".#"])      # → 2  (po skosie to nie sąsiedzi)
count_islands([])                # → 0
largest_island(["...", "..."])   # → 0
```

## Ograniczenia

- `0 ≤ len(grid) ≤ 100`; wszystkie wiersze mają tę samą długość od 1 do 100 i składają się tylko
  ze znaków `#` i `.`.
- Oczekiwana złożoność: O(w · k) dla mapy o `w` wierszach i `k` kolumnach — każde pole wystarczy
  odwiedzić stałą liczbę razy.
