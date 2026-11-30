# Schody

Na górę prowadzą schody o `n` stopniach. Jednym krokiem pokonujesz jeden albo dwa stopnie.
Napisz funkcję `count_ways(n)`, która zwraca, na ile różnych sposobów da się wejść na sam szczyt.

Sposoby różnią się kolejnością kroków: na trzy stopnie wejdziesz jako `1+1+1`, `1+2` albo `2+1`,
czyli na trzy sposoby. Dla `n = 0` jest dokładnie jeden sposób — nie robić żadnego kroku.

## Przykłady

```python
count_ways(1)    # → 1
count_ways(2)    # → 2  (1+1 albo 2)
count_ways(3)    # → 3  (1+1+1, 1+2, 2+1)
count_ways(10)   # → 89
```

## Ograniczenia

- `0 ≤ n ≤ 90` — wynik dla 90 stopni ma 19 cyfr, ale `int` w Pythonie nie ma górnej granicy.
- Rozwiązanie ma działać w czasie O(n). Wypisywanie wszystkich sposobów po kolei byłoby za wolne:
  dla 90 stopni jest ich ponad 4 tryliony.
