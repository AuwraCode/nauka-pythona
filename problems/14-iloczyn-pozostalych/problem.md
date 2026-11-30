# Iloczyn pozostałych

W grze karcianej każda karta ma mnożnik — liczbę całkowitą, także zero albo liczbę ujemną.
Siła karty w ręce to iloczyn mnożników **wszystkich pozostałych** kart. Napisz funkcję
`products_except_self(numbers)`, która zwraca nową listę tej samej długości co `numbers`:
na pozycji `i` ma stać iloczyn wszystkich liczb z `numbers` poza tą spod indeksu `i`.

Najprostszy pomysł — pomnożyć wszystko i podzielić przez `numbers[i]` — zawodzi, gdy w liście jest
zero. Rozwiąż zadanie bez dzielenia. Lista może zawierać jedno zero, kilka zer i liczby ujemne.

## Przykłady

```python
products_except_self([2, 3, 4])        # → [12, 8, 6]
products_except_self([5, 0, 2])        # → [0, 10, 0]
products_except_self([0, 3, 0])        # → [0, 0, 0]
products_except_self([-1, 2, -3, 4])   # → [-24, 12, -8, 6]
```

## Ograniczenia

- `2 ≤ len(numbers) ≤ 100 000`, `-30 ≤ numbers[i] ≤ 30` — iloczyny bywają ogromne, ale `int`
  w Pythonie nie ma górnej granicy.
- Oczekiwana złożoność: O(n), bez dzielenia. Liczenie każdego iloczynu od nowa to O(n²).
