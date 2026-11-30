## Podpowiedź 1

Licz wyniki dla wszystkich kwot od 0 do `amount` po kolei i zapisuj je w liście. Wynik dla kwoty 0
znasz od razu. Przy kwocie `x` pomyśl o **ostatniej** monecie: jeśli to moneta `c`, zostaje reszta
`x - c` — kwota mniejsza, której wynik już masz w liście.

## Podpowiedź 2

W `min_coins` niech `fewest[x]` to najmniejsza liczba monet dla kwoty `x`, a `None` oznacza „nie da
się”. `fewest[x]` to najmniejsza z wartości `fewest[x - c] + 1` dla monet `c ≤ x`, przy których
`fewest[x - c]` nie jest `None`. Start: `fewest = [0] + [None] * amount`.

W `count_change` pułapką jest kolejność. Pętla po kwotach na zewnątrz policzy `1 + 2` i `2 + 1` jako
dwa sposoby. Odwróć pętle: na zewnątrz nominały, w środku kwoty. Wtedy każdy sposób powstaje „najpierw
z monet pierwszego nominału, potem drugiego…” i liczy się raz. Start: `ways = [1] + [0] * amount`.
Dla kwot do 5 i nominałów `[1, 2]`:

```text
kwota               0  1  2  3  4  5
ways na start       1  0  0  0  0  0
ways po nominale 1  1  1  1  1  1  1
ways po nominale 2  1  1  2  2  3  3
```

## Podpowiedź 3

```python
fewest = [0] + [None] * amount
for value in range(1, amount + 1):
    for coin in coins:
        if coin <= value and fewest[value - coin] is not None:
            ...   # czy fewest[value - coin] + 1 to nowe minimum?

ways = [1] + [0] * amount
for coin in coins:
    for value in range(coin, amount + 1):
        ways[value] += ...
```
