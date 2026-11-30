# Najlepszy moment na sprzedaż

Lista `prices` to ceny jednej akcji z kolejnych dni: `prices[0]` z pierwszego dnia, `prices[1]`
z drugiego i tak dalej. Możesz kupić jedną akcję któregoś dnia i sprzedać ją któregoś
z **późniejszych** dni. Napisz funkcję `max_profit(prices)`, która zwraca największy możliwy
zysk, czyli różnicę między ceną sprzedaży a ceną kupna.

Kolejność dni ma znaczenie: nie wystarczy odjąć najniższej ceny od najwyższej, bo najwyższa
może wypaść wcześniej niż najniższa. Gdy żadna transakcja nie przynosi zysku (ceny tylko
spadają albo stoją w miejscu), zwróć `0` — lepiej wtedy nic nie kupować. Tak samo dla listy,
która ma mniej niż dwie ceny.

## Przykłady

```python
max_profit([12, 9, 14, 8, 11, 10])   # → 5  (kupno za 9, sprzedaż za 14)
max_profit([5, 30, 1, 20])           # → 25 (nie 29: 30 jest przed 1)
max_profit([20, 18, 15, 15, 9])      # → 0  (ceny tylko spadają)
max_profit([42])                     # → 0
```

## Ograniczenia

- `0 ≤ len(prices) ≤ 100 000`, ceny to liczby całkowite od 0 do 10 000.
- Rozwiązanie ma działać w czasie O(n). Sprawdzenie wszystkich par dni to O(n²) —
  dla 100 000 cen prawie 5 miliardów par.
