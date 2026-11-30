# Liczby rzymskie

Liczby rzymskie zapisuje się symbolami `I` = 1, `V` = 5, `X` = 10, `L` = 50, `C` = 100, `D` = 500
i `M` = 1000, od największego do najmniejszego, a ich wartości się sumuje:
`MMXXVI` = 1000 + 1000 + 10 + 10 + 5 + 1 = 2026.

Symbole `I`, `X`, `C` i `M` mogą stać obok siebie najwyżej trzy razy, a `V`, `L` i `D` — tylko raz.
Zamiast czterech jednakowych symboli stosuje się odejmowanie (mniejszy symbol przed większym),
ale wyłącznie w sześciu parach: `IV` = 4, `IX` = 9, `XL` = 40, `XC` = 90, `CD` = 400 i `CM` = 900.
Na przykład `MCMXCIV` = 1000 + 900 + 90 + 4 = 1994.

## Zadanie

1. **`to_roman(number)`** — zamienia liczbę z zakresu 1–3999 na zapis rzymski:
   `to_roman(4)` → `"IV"`, `to_roman(1994)` → `"MCMXCIV"`, `to_roman(2026)` → `"MMXXVI"`,
   `to_roman(3999)` → `"MMMCMXCIX"`.
   - liczba spoza zakresu (`0`, ujemna, większa niż `3999`) → `ValueError`;
   - argument, który nie jest liczbą całkowitą → `TypeError`; liczbami całkowitymi nie są tu
     także `4.0` ani `True`.
2. **`from_roman(text)`** — operacja odwrotna: `from_roman("XLII")` → `42`,
   `from_roman("MCMXCIV")` → `1994`.
   Przyjmuj tylko poprawny zapis — dokładnie taki, jaki zwraca `to_roman`. Każdy inny napis
   → `ValueError`, na przykład:
   - `""` — pusty napis;
   - `"ABC"`, `"xiv"`, `"X V"` — znaki spoza `IVXLCDM` (także małe litery i spacje);
   - `"IIII"`, `"VV"`, `"MMMM"` — za dużo powtórzeń;
   - `"IC"`, `"IM"`, `"VX"` — odejmowanie spoza sześciu dozwolonych par;
   - `"IXX"` — symbole w złej kolejności (19 to `"XIX"`).

   Argument, który nie jest napisem → `TypeError`.

Dla każdej liczby od 1 do 3999 musi zachodzić `from_roman(to_roman(n)) == n`.
