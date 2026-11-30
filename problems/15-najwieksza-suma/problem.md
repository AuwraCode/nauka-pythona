# Największa suma fragmentu

Kawiarnia zapisuje bilans każdego dnia: zysk to liczba dodatnia, strata — ujemna. Który okres
kolejnych dni przyniósł największy łączny zysk? Napisz funkcję `max_subarray(numbers)`, która
znajduje niepusty spójny fragment listy `numbers` o największej sumie i zwraca krotkę
`(suma, start, koniec)`, gdzie `start` i `koniec` to indeksy pierwszego i ostatniego elementu
fragmentu (koniec włącznie).

Jeśli największą sumę ma kilka fragmentów, wybierz ten, który zaczyna się najwcześniej, a spośród
zaczynających się w tym samym miejscu — najkrótszy. Fragment musi mieć co najmniej jeden element,
więc gdy wszystkie liczby są ujemne, wynikiem jest największa z nich jako fragment jednoelementowy.

## Przykłady

```python
max_subarray([4, -6, 3, 5, -2, 4, -9, 1])   # → (10, 2, 5)
# fragment [3, 5, -2, 4]: 3 + 5 - 2 + 4 = 10
max_subarray([-4, -2, -7])                  # → (-2, 1, 1)
max_subarray([3, -3, 3])                    # → (3, 0, 0)
# sumę 3 mają [3], [3, -3, 3] i ostatnie [3]; od indeksu 0
# zaczynają się dwa pierwsze, a krótszy z nich to [3]
max_subarray([0, 0, 5])                     # → (5, 0, 2)
# sumę 5 mają [0, 0, 5], [0, 5] i [5]; najwcześniej zaczyna się
# pierwszy z nich
```

## Ograniczenia

- `1 ≤ len(numbers) ≤ 100 000`, `-10 000 ≤ numbers[i] ≤ 10 000`.
- Oczekiwana złożoność: O(n), czyli jedno przejście po liście. Sprawdzenie wszystkich par
  (start, koniec) daje dobry wynik, ale zajmuje O(n²).
