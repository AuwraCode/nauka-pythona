# Deszczówka

Makieta terenu to rząd kolumn z klocków, każda o szerokości 1 — lista `heights` podaje ich
wysokości od lewej do prawej. Po ulewie woda wypełnia zagłębienia między kolumnami, a jej nadmiar
spływa poza makietę za skrajnymi kolumnami. Napisz funkcję `trapped_water(heights)`, która
zwraca, ile jednostek wody (kratek 1 × 1) zostaje na makiecie.

Nad kolumną woda sięga do wysokości niższej z dwóch ścian: najwyższej kolumny po jej lewej
stronie i najwyższej po prawej. Jeśli sama kolumna jest co najmniej tak wysoka, nad nią wody nie
ma. Gdy kolumn jest mniej niż trzy (także dla pustej listy), wynik to `0` — woda nie ma się czego
trzymać.

## Przykłady

```python
trapped_water([4, 1, 3, 0, 2])      # → 4
# widok z boku (█ — klocek, ~ — woda):
# █
# █ ~ █
# █ ~ █ ~ █
# █ █ █ ~ █
trapped_water([5, 2, 1, 2, 1, 5])   # → 14  (wodę trzymają obie piątki)
trapped_water([1, 2, 3, 2, 1])      # → 0  (z górki wszystko spływa)
trapped_water([6, 2])               # → 0
```

## Ograniczenia

- `0 ≤ len(heights) ≤ 10⁵`, `0 ≤ heights[i] ≤ 10⁴` — zawsze liczby całkowite, nie trzeba tego
  sprawdzać.
- Rozwiązanie ma działać w czasie O(n) i zużywać O(1) dodatkowej pamięci, czyli obejść się bez
  list pomocniczych. Wersja z listami maksimów (O(n) pamięci) też przejdzie testy, ale spróbuj
  zejść do kilku zmiennych.
