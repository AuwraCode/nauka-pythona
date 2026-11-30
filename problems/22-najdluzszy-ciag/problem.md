# Najdłuższy ciąg kolejnych liczb

Aplikacja do nauki zapisuje numer dnia przy każdej ukończonej sesji — w przypadkowej kolejności,
a jeśli jednego dnia było kilka sesji, ten sam numer pojawia się kilka razy. Dni liczy się od
wybranego dnia startowego, więc numery mogą być też ujemne. Napisz funkcję
`longest_consecutive(numbers)`, która zwraca długość najdłuższej serii dni z rzędu, czyli
najdłuższego ciągu liczb całkowitych `x, x + 1, x + 2, …`, z których każda występuje w `numbers`.

Kolejność liczb na liście nie ma znaczenia, a powtórzenia nie wydłużają serii: `[3, 3, 4]` to seria
3, 4 o długości 2. Dla pustej listy wynikiem jest 0.

## Przykłady

```python
longest_consecutive([7, 3, 9, 4, 8, 5, 21])     # → 3  (3–5 albo 7–9)
longest_consecutive([12, 10, 11, 10, 13, 40])   # → 4  (10, 11, 12, 13)
longest_consecutive([-1, 1, 0, -3])             # → 3  (-1, 0, 1)
longest_consecutive([5, 5, 5])                  # → 1
longest_consecutive([])                         # → 0
```

## Ograniczenia

- `0 ≤ len(numbers) ≤ 100 000`, `-10⁹ ≤ numbers[i] ≤ 10⁹`.
- Oczekiwana złożoność: O(n). Posortowanie listy (O(n log n)) też prowadzi do celu, ale da się
  szybciej.
