# Wyszukiwanie binarne

Wyszukiwanie binarne szuka wartości w **posortowanej** liście i w każdym kroku odrzuca połowę
przeszukiwanego zakresu, dlatego działa w czasie O(log n): w milionie elementów wystarczy około
20 porównań. Na rozmowach pojawia się w wielu wariantach.

## Zadanie

Każda funkcja dostaje listę `items` posortowaną rosnąco (może zawierać powtórzenia; nie musisz
sprawdzać, czy jest posortowana) i ma działać w czasie O(log n). Napisz własną implementację —
bez modułu `bisect` i bez metod `list.index` czy `list.count`.

1. **`binary_search(items, target)`** — indeks **pierwszego** wystąpienia `target` albo `-1`,
   jeśli `target` nie ma na liście:
   - `binary_search([1, 3, 5, 7, 9], 7)` → `3`
   - `binary_search([1, 3, 5, 7, 9], 4)` → `-1`
   - `binary_search([1, 2, 2, 2, 3], 2)` → `1`
2. **`insert_position(items, target)`** — indeks, pod który trzeba wstawić `target`, żeby lista
   została posortowana; gdy `target` już jest na liście — indeks przed wszystkimi jego wystąpieniami:
   - `insert_position([1, 3, 5, 7], 4)` → `2`
   - `insert_position([1, 3, 5, 7], 0)` → `0`, `insert_position([1, 3, 5, 7], 8)` → `4`
   - `insert_position([1, 2, 2, 3], 2)` → `1`
3. **`count_occurrences(items, target)`** — liczba wystąpień `target`:
   - `count_occurrences([1, 2, 2, 2, 3], 2)` → `3`
   - `count_occurrences([1, 3], 2)` → `0`

Dla pustej listy funkcje zwracają kolejno `-1`, `0` i `0`. Elementy nie muszą być liczbami —
wystarczy, że da się je porównać (np. napisy). Gdy `items` nie jest listą → `TypeError`.
