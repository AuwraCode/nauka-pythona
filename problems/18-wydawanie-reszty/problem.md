# Wydawanie reszty

Automat z biletami wydaje resztę monetami o nominałach z listy `coins` i ma nieograniczony zapas
każdego z nich. Napisz dwie funkcje:

- `min_coins(amount, coins)` — zwraca najmniejszą liczbę monet, które razem dają dokładnie `amount`.
  Jeśli tej kwoty nie da się ułożyć, zwraca `None`, a dla `amount = 0` zwraca `0` (zero monet).
- `count_change(amount, coins)` — zwraca, na ile różnych sposobów da się ułożyć `amount`. Sposoby
  różnią się liczbą monet poszczególnych nominałów, a nie kolejnością: `4 + 1 + 1` i `1 + 4 + 1`
  to ten sam sposób. Kwotę `0` układa się na dokładnie jeden sposób (bez monet), a kwotę, której
  nie da się ułożyć — na `0` sposobów.

Uwaga: branie zawsze największej monety, która się mieści, nie zawsze daje najmniej monet. Przy
nominałach 1, 4 i 6 kwotę 8 lepiej wydać jako `4 + 4` niż `6 + 1 + 1`.

## Przykłady

```python
min_coins(8, [1, 4, 6])      # → 2  (4 + 4)
count_change(8, [1, 4, 6])   # → 4
# 1+1+1+1+1+1+1+1, 4+1+1+1+1, 4+4, 6+1+1
min_coins(7, [2, 4])         # → None  (monety są parzyste, a 7 nie)
count_change(7, [2, 4])      # → 0
min_coins(0, [3])            # → 0
count_change(0, [3])         # → 1
```

## Ograniczenia

- `0 ≤ amount ≤ 10 000`; `coins` to niepusta lista różnych liczb całkowitych od 1 do 10 000,
  w dowolnej kolejności.
- Oczekiwana złożoność obu funkcji: O(amount · len(coins)). Wypisywanie wszystkich sposobów
  po kolei byłoby za wolne — dla 5 zł w polskich monetach jest ich ponad 6 milionów.
