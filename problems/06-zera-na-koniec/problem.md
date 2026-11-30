# Zera na koniec

Napisz funkcję `move_zeros(numbers)`, która przestawia elementy listy `numbers` tak, żeby
wszystkie zera znalazły się na jej końcu, a pozostałe liczby zachowały swoją wzajemną
kolejność. Liczb nie sortuj: z `[0, 3, 0, 1]` ma powstać `[3, 1, 0, 0]`, a nie `[1, 3, 0, 0]`.

Funkcja zmienia listę **w miejscu** — tę samą, którą dostała — i zwraca `None`, tak jak
metoda `sort()`. Nie zwracaj nowej listy: wywołujący sprawdzi zawartość swojej listy
po wywołaniu funkcji.

## Przykłady

```python
numbers = [0, 4, 0, 0, 7, 2]
move_zeros(numbers)   # → None
numbers               # → [4, 7, 2, 0, 0, 0]

numbers = [5, 0, -3, 0, 8]
move_zeros(numbers)
numbers               # → [5, -3, 8, 0, 0]
```

## Ograniczenia

- `0 ≤ len(numbers) ≤ 100 000`, elementy to liczby całkowite (także ujemne).
- Oczekiwana złożoność: O(n) czasu i O(1) dodatkowej pamięci — da się to zrobić bez
  pomocniczej listy. Usuwanie zer przez `remove` i dopisywanie ich na końcu to O(n²).
