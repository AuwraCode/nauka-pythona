# Wspólny początek

Po wpisaniu w terminalu początku nazwy pliku i wciśnięciu Tab powłoka dopisuje tyle znaków,
ile mają wspólnych wszystkie pasujące nazwy. Napisz funkcję `common_prefix(words)`, która
zwraca najdłuższy napis będący początkiem każdego słowa z listy `words`.

Jeśli słowa nie mają wspólnego początku (różnią się już pierwsze znaki), zwróć pusty napis
`""` — tak samo dla pustej listy. Dla listy z jednym słowem wynikiem jest całe to słowo.
Wielkość liter ma znaczenie: `"Kot"` i `"kot"` nie mają wspólnego początku.

## Przykłady

```python
common_prefix(["przystanek", "przystań", "przysmak"])  # → "przys"
common_prefix(["dom", "domek", "domowy"])              # → "dom"
common_prefix(["sok", "kos"])                          # → ""
common_prefix(["samotność"])                           # → "samotność"
common_prefix([])                                      # → ""
```

## Ograniczenia

- `0 ≤ len(words) ≤ 1000`, każde słowo ma od 0 do 100 znaków.
- Rozwiązanie ma działać w czasie O(S), gdzie S to łączna liczba znaków wszystkich słów.
