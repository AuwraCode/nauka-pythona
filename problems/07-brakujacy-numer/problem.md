# Brakujący numer

Na starcie biegu stanęło `n + 1` zawodników z numerami od `0` do `n`. Na mecie sędzia zapisał
numery w kolejności dobiegania — wszystkie poza jednym, bo jeden zawodnik nie dotarł.
Napisz funkcję `missing_number(numbers)`, która dostaje listę zapisanych numerów i zwraca
numer zawodnika, którego zabrakło.

Na liście jest `n` różnych liczb, więc `n` to po prostu jej długość. Brakować może dowolnego
numeru, także `0` albo `n`. Pusta lista oznacza bieg z jednym zawodnikiem (numer `0`),
który nie dobiegł — wtedy wynik to `0`.

## Przykłady

```python
missing_number([4, 2, 0, 1])   # → 3
missing_number([1, 2, 3])      # → 0
missing_number([0, 1, 2])      # → 3  (brakuje największego numeru)
missing_number([])             # → 0
```

## Ograniczenia

- `0 ≤ len(numbers) ≤ 100 000`; liczby na liście są różne i należą do zakresu od `0`
  do `len(numbers)`, więc brakuje dokładnie jednej.
- Rozwiązanie ma działać w czasie O(n). Sprawdzanie `in` na liście dla każdego numeru
  z zakresu to O(n²).
