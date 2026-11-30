# Kolumny arkusza

W arkuszu kalkulacyjnym kolumny mają nazwy z wielkich liter. Najpierw są jednoliterowe,
od `A` do `Z`, potem dwuliterowe: `AA`, `AB`, …, `AZ`, `BA`, …, `ZZ`, a po nich trzyliterowe,
od `AAA` w górę. Napisz dwie funkcje: `column_name(number)` zamienia numer kolumny (liczony
od 1) na jej nazwę, a `column_number(name)` — nazwę z powrotem na numer.

To przypomina zapis liczby w systemie o podstawie 26, z jedną różnicą: nie ma cyfry zero.
Litery mają wartości od `A` = 1 do `Z` = 26, więc po `Z` (26) przychodzi `AA` (27),
a po `AZ` (52) — `BA` (53).

Literę zamienisz na liczbę i z powrotem wbudowanymi funkcjami `ord` i `chr`: `ord("A")`
to `65`, a `chr(66)` to `"B"` — kolejne litery alfabetu mają kolejne kody.

## Przykłady

```python
column_name(1)         # → "A"
column_name(26)        # → "Z"
column_name(27)        # → "AA"
column_name(702)       # → "ZZ"
column_name(703)       # → "AAA"
column_number("BA")    # → 53
column_number("XFD")   # → 16384 (ostatnia kolumna wielu arkuszy)
```

## Ograniczenia

- `1 ≤ number ≤ 1 000 000 000`.
- `name` ma od 1 do 7 wielkich liter od `A` do `Z` (bez polskich znaków).
- Obie funkcje mają działać w czasie O(k), gdzie k to liczba liter nazwy. Wypisywanie
  po kolei wszystkich nazw aż do szukanej byłoby dla numerów rzędu miliarda za wolne.
