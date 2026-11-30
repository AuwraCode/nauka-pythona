# Trójkąt Pascala

Trójkąt Pascala buduje się wierszami. Wiersz 0 to sama jedynka. Każdy kolejny wiersz jest
o jedną liczbę dłuższy: na brzegach ma jedynki, a każda liczba w środku to suma dwóch liczb
stojących nad nią — po lewej i po prawej stronie.

```
        1          ← wiersz 0
       1 1         ← wiersz 1
      1 2 1        ← wiersz 2
     1 3 3 1       ← wiersz 3
    1 4 6 4 1      ← wiersz 4
```

Napisz dwie funkcje. `pascal_row(n)` zwraca wiersz o numerze `n` (licząc od zera) jako listę
liczb. `pascal_triangle(rows)` zwraca listę pierwszych `rows` wierszy, czyli wierszy od 0
do `rows - 1`; dla `rows = 0` zwraca pustą listę.

## Przykłady

```python
pascal_row(0)        # → [1]
pascal_row(4)        # → [1, 4, 6, 4, 1]
pascal_row(6)        # → [1, 6, 15, 20, 15, 6, 1]
pascal_triangle(3)   # → [[1], [1, 1], [1, 2, 1]]
pascal_triangle(0)   # → []
```

## Ograniczenia

- `0 ≤ n ≤ 50`, `0 ≤ rows ≤ 50`.
- Oczekiwana złożoność: O(n²) dla `pascal_row(n)` i O(rows²) dla `pascal_triangle(rows)` —
  tyle liczb jest w wierszach, które trzeba policzyć.
