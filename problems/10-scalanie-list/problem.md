# Scalanie posortowanych list

Dwie stacje pogodowe przesłały pomiary temperatury — każda swoje, posortowane od najniższej
do najwyższej. Napisz funkcję `merge_sorted(left, right)`, która z dwóch takich list tworzy
jedną nową listę — też posortowaną od najmniejszej do największej liczby — ze wszystkimi
elementami obu list. Powtórzenia zostają: jeśli `5` jest w obu listach, w wyniku pojawi się
dwa razy.

Listy wejściowe mają zostać bez zmian, a wynik ma być nową listą, także wtedy, gdy jedna
z list jest pusta. Nie używaj `sort()` ani `sorted()`: skoro obie listy są już posortowane,
wystarczy przejść po każdej z nich jeden raz.

## Przykłady

```python
merge_sorted([1, 4, 9], [2, 3, 10, 12])   # → [1, 2, 3, 4, 9, 10, 12]
merge_sorted([2, 5, 5], [5, 7])           # → [2, 5, 5, 5, 7]
merge_sorted([-8, 0], [-5, -3, 4])        # → [-8, -5, -3, 0, 4]
merge_sorted([], [6, 8])                  # → [6, 8]
```

## Ograniczenia

- `0 ≤ len(left) ≤ 100 000` i `0 ≤ len(right) ≤ 100 000`; elementy to liczby całkowite
  (także ujemne), a każda lista jest posortowana niemalejąco — równe liczby mogą stać
  obok siebie.
- Rozwiązanie ma działać w czasie O(n + m), gdzie n i m to długości list.
