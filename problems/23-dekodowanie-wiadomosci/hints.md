## Podpowiedź 1

Ostatnia litera wiadomości to albo ostatnia cyfra (jeśli nie jest zerem), albo dwie ostatnie cyfry
(jeśli tworzą liczbę od 10 do 26). Gdy znasz liczbę sposobów odczytania napisu bez ostatniej cyfry
i bez dwóch ostatnich cyfr, wynik to suma tych z nich, które pasują. Przypomina to problem „Schody”:
tam ostatni krok miał 1 albo 2 stopnie, tu ostatnia litera ma 1 albo 2 cyfry.

## Podpowiedź 2

Niech `ways[i]` oznacza liczbę sposobów odczytania pierwszych `i` cyfr, a `ways[0] = 1` (pusty
początek). Dla `i` od 1 do `n`:

- jeśli `digits[i - 1] != "0"`, dodaj `ways[i - 1]`,
- jeśli `i >= 2` i `10 <= int(digits[i - 2:i]) <= 26`, dodaj `ways[i - 2]`.

`int("05")` to `5`, więc warunek „od 10” sam odrzuci kody z zerem na początku. Dla `"2611"`:

```text
i  początek  ostatnia cyfra  dwie ostatnie  ways[i]
0  -         -               -              1
1  2         2 (tak)         -              1
2  26        6 (tak)         26 (tak)       1 + 1 = 2
3  261       1 (tak)         61 (nie)       2
4  2611      1 (tak)         11 (tak)       2 + 2 = 4
```

## Podpowiedź 3

```python
n = len(digits)
ways = [0] * (n + 1)
ways[0] = 1
for i in range(1, n + 1):
    if digits[i - 1] != "0":
        ways[i] += ...
    if i >= 2 and ...:
        ways[i] += ...
return ways[n]
```
