# Największy prostokąt

Wzdłuż ulicy stoją jedna przy drugiej kamienice o szerokości 1 i wysokościach z listy `heights`.
Na ich frontowych ścianach ma zawisnąć jak największy prostokątny baner: dolną krawędzią przy
samej ziemi i w całości na ścianach — nigdzie nie może wystawać ponad dach. Napisz funkcję
`largest_rectangle(heights)`, która zwraca największe możliwe pole takiego banera.

Baner zajmuje jedną albo kilka sąsiednich kamienic, a jego wysokość ogranicza najniższa z nich:
na kamienicach o wysokościach `3, 5, 4` zmieści się baner 3 × 3, czyli o polu 9. Wysokość 0 to
pusta działka — baner nie może przez nią przechodzić. Dla pustej listy zwróć `0`.

## Przykłady

```python
largest_rectangle([3, 1, 3, 2, 2])   # → 6  (trzy ostatnie, wysokość 2)
largest_rectangle([6, 1, 6])         # → 6  (jedna kamienica)
largest_rectangle([2, 3, 4, 5])      # → 9  (baner 3 × 3 na 3, 4, 5)
largest_rectangle([4, 4, 4])         # → 12
largest_rectangle([])                # → 0
```

## Ograniczenia

- `0 ≤ len(heights) ≤ 10⁵`, `0 ≤ heights[i] ≤ 10⁴` — zawsze liczby całkowite, nie trzeba tego
  sprawdzać.
- Rozwiązanie ma działać w czasie O(n). Sprawdzenie wszystkich par „pierwsza i ostatnia kamienica
  pod banerem” to O(n²), czyli dla 10⁵ kamienic miliardy operacji.
