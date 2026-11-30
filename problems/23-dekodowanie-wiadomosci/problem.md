# Dekodowanie wiadomości

Tajne liściki na obozie szyfruje się, zamieniając każdą literę na jej numer w alfabecie: `A = 1`,
`B = 2`, …, `Z = 26` (26 liter alfabetu łacińskiego, bez polskich znaków). Numery zapisuje się
jednym ciągiem, bez odstępów — i tu zaczyna się kłopot: `"25"` może oznaczać `BE` (2, 5) albo
`Y` (25).

Napisz funkcję `count_decodings(digits)`, która zwraca, na ile sposobów da się podzielić napis
`digits` na kody liter. Kod to liczba od 1 do 26 zapisana bez zer z przodu: ani `"05"`, ani samo
`"0"` nie jest kodem żadnej litery, za to `"10"` i `"20"` są (`J` i `T`). Jeśli napisu nie da się
w całości podzielić na kody, wynikiem jest `0`. Pusty napis da się odczytać na dokładnie jeden
sposób — jako pustą wiadomość.

## Przykłady

```python
count_decodings("25")     # → 2  (BE, Y)
count_decodings("2611")   # → 4  (BFAA, BFK, ZAA, ZK)
count_decodings("105")    # → 1  (JE — "05" to nie kod)
count_decodings("30")     # → 0  (30 > 26, a samo 0 to nie kod)
count_decodings("07")     # → 0
count_decodings("")       # → 1
```

## Ograniczenia

- `0 ≤ len(digits) ≤ 100`; napis składa się tylko z cyfr od `0` do `9`.
- Wynik bywa ogromny — dla 100 jedynek ma 21 cyfr — ale `int` w Pythonie nie ma górnej granicy.
- Oczekiwana złożoność: O(n). Wypisywanie wszystkich podziałów po kolei byłoby za wolne.
