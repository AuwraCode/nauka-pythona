# Do cieplejszego dnia

Stacja pogodowa zapisała średnie temperatury z kolejnych dni, w pełnych stopniach. Napisz funkcję
`days_until_warmer(temperatures)`, która dla każdego dnia mówi, ile dni trzeba czekać na pierwszy
dzień **cieplejszy** od niego. Wynik to lista tej samej długości: na pozycji `i` stoi liczba dni
od dnia `i` do najbliższego późniejszego dnia o wyższej temperaturze.

Liczy się tylko temperatura wyższa — dzień z taką samą temperaturą nie kończy czekania. Jeśli
cieplejszy dzień już nie nadejdzie, na tej pozycji stoi `0`. Dla pustej listy wynikiem jest pusta
lista.

## Przykłady

```python
days_until_warmer([12, 14, 13, 11, 15, 15, 10])
# → [1, 3, 2, 1, 0, 0, 0]
# po dniu z 14° cieplej robi się dopiero po 3 dniach (15°)
days_until_warmer([-3, -5, -1])   # → [2, 1, 0]
days_until_warmer([5, 5, 5])      # → [0, 0, 0]
# taka sama temperatura to jeszcze nie cieplej
days_until_warmer([])             # → []
```

## Ograniczenia

- `0 ≤ len(temperatures) ≤ 100 000`, `-50 ≤ temperatures[i] ≤ 50`.
- Oczekiwana złożoność: O(n). Szukanie cieplejszego dnia od każdego dnia osobno to O(n²) — tak
  wychodzi na przykład wtedy, gdy temperatury cały czas spadają.
