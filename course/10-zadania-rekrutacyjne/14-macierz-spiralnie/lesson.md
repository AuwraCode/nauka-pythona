# Macierz spiralnie

Macierz to lista wierszy równej długości. Odczyt spiralny zaczyna się w lewym górnym rogu i biegnie
zgodnie z ruchem wskazówek zegara po obwodzie — górny wiersz w prawo, prawa kolumna w dół, dolny
wiersz w lewo, lewa kolumna w górę — a potem tak samo po coraz mniejszych obwodach, aż do środka:

```
1 → 2 → 3
        ↓
4 → 5   6      →   [1, 2, 3, 6, 9, 8, 7, 4, 5]
↑       ↓
7 ← 8 ← 9
```

## Zadanie

1. **`spiral_order(matrix)`** — lista elementów macierzy w kolejności spiralnej:

   ```python
   spiral_order([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
   # [1, 2, 3, 6, 9, 8, 7, 4, 5]
   spiral_order([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]])
   # [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]
   ```

   - macierz nie musi być kwadratowa, a jeden wiersz albo jedna kolumna to też macierz:
     `spiral_order([[1, 2, 3]])` → `[1, 2, 3]`, `spiral_order([[1], [2], [3]])` → `[1, 2, 3]`;
   - `[]` i macierz z pustymi wierszami, np. `[[], []]` → `[]`;
   - macierz wejściowa nie może się zmienić;
   - wiersze różnej długości → `ValueError`.
2. **`spiral_matrix(n)`** — macierz `n × n` z liczbami od `1` do `n²` wpisanymi spiralnie:

   ```python
   spiral_matrix(3)
   # [[1, 2, 3],
   #  [8, 9, 4],
   #  [7, 6, 5]]
   ```

   `spiral_matrix(0)` → `[]`; ujemne `n` → `ValueError`.

`TypeError` zgłoś, gdy `matrix` nie jest listą albo któryś z jej wierszy nie jest listą, a także
gdy `n` nie jest liczbą całkowitą.
