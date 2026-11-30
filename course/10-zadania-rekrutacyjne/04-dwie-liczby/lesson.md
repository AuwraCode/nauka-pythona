# Dwie liczby o zadanej sumie

„Two sum” to jedno z najczęściej zadawanych zadań na rozmowach: w liście liczb znajdź dwie,
które dają zadaną sumę. Rozwiązanie z dwiema zagnieżdżonymi pętlami działa w czasie O(n²),
a od kandydata oczekuje się O(n).

## Zadanie

Elementy `numbers` i `target` to liczby całkowite (także ujemne). Para to dwa **różne indeksy**
`i < j` — ten sam element nie może być użyty dwa razy, ale dwa równe elementy pod różnymi indeksami
tworzą parę.

1. **`two_sum(numbers, target)`** — zwraca krotkę `(i, j)`, dla której
   `numbers[i] + numbers[j] == target`, albo `None`, jeśli takiej pary nie ma.
   - `two_sum([2, 7, 11, 15], 9)` → `(0, 1)`
   - `two_sum([3, 2, 4], 6)` → `(1, 2)` — `3 + 3` odpada, bo trójka występuje tylko raz
   - `two_sum([3, 3], 6)` → `(0, 1)`
   - `two_sum([1, 2, 3], 7)` → `None`; pusta lista i lista z jednym elementem → `None`
   - gdy pasuje kilka par, zwróć tę o najmniejszym `j`, a przy równym `j` — o najmniejszym `i`:
     `two_sum([1, 3, 2, 4], 5)` → `(1, 2)` (para `(0, 3)` kończy się dalej),
     `two_sum([2, 2, 5], 7)` → `(0, 2)`.
2. **`count_pairs(numbers, target)`** — liczba wszystkich par indeksów `i < j`, dla których
   `numbers[i] + numbers[j] == target`.
   - `count_pairs([1, 5, 7, -1, 5], 6)` → `3` (`1 + 5`, `1 + 5` i `7 + (-1)`)
   - `count_pairs([1, 1, 1, 1], 2)` → `6`
   - `count_pairs([], 5)` → `0`

Obie funkcje mają działać w czasie O(n).

`TypeError` zgłoś, gdy `numbers` nie jest listą, gdy któryś z jej elementów nie jest liczbą całkowitą
albo gdy `target` nie jest liczbą całkowitą.
