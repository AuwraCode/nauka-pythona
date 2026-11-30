## Podpowiedź 1

Wrzuć liczby do zbioru: znikną powtórzenia, a pytanie „czy liczba `x` jest na liście?” zajmie
chwilę niezależnie od długości listy. Od każdej liczby da się wtedy „iść w górę” — sprawdzać
`x + 1`, `x + 2`, … dopóki kolejne liczby są w zbiorze.

## Podpowiedź 2

Chodzenie w górę od **każdej** liczby byłoby za wolne: dla liczb od 1 do 100 000 to około
5 miliardów kroków. Zaczynaj więc tylko od początku serii — od takiej liczby `x`, dla której `x - 1`
nie ma w zbiorze. Wtedy każdą liczbę odwiedzisz w pętli `while` najwyżej raz.

Dla `[7, 3, 9, 4, 8, 5, 21]`:

```text
liczba  czy jest liczba - 1?  co robimy
3       nie                   początek serii 3, 4, 5 -> długość 3
4, 5    tak                   pomijamy
7       nie                   początek serii 7, 8, 9 -> długość 3
8, 9    tak                   pomijamy
21      nie                   początek serii 21 -> długość 1
```

## Podpowiedź 3

```python
present = set(numbers)
best = 0
for number in present:
    if number - 1 in present:
        continue                 # to nie jest początek serii
    length = 1
    while ...:
        length += 1
    best = ...
return best
```
