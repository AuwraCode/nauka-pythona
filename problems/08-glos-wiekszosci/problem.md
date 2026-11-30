# Głos większości

Znajomi głosują, co zamówić na wspólny wieczór. Propozycja wygrywa tylko wtedy, gdy dostała
**ponad połowę** wszystkich głosów. Napisz funkcję `majority(votes)`, która zwraca ten element
listy `votes`, który występuje w niej więcej niż `len(votes) / 2` razy, albo `None`, jeśli
takiego nie ma.

Dokładnie połowa to za mało: przy `["pizza", "sushi", "pizza", "sushi"]` nikt nie wygrywa.
Nie wystarczy też być najczęstszym — przy pięciu głosach zwycięzca potrzebuje co najmniej
trzech. Pusta lista oznacza, że nikt nie głosował, więc wynik to `None`.

## Przykłady

```python
majority(["pizza", "ramen", "pizza", "pizza"])   # → "pizza" (3 z 4)
majority(["pizza", "sushi", "pizza", "sushi"])   # → None (2 z 4)
majority([2, 2, 5, 7, 9])                        # → None (2 z 5)
majority([3, 1, 3])                              # → 3
majority([])                                     # → None
```

## Ograniczenia

- `0 ≤ len(votes) ≤ 100 000`; głosy to napisy albo liczby całkowite (w jednej liście
  wszystkie tego samego typu).
- Rozwiązanie ma działać w czasie O(n). Liczenie `votes.count(...)` osobno dla każdego
  głosu to O(n²).
