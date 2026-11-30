## Podpowiedź 1

Iloczyn wszystkiego poza `numbers[i]` to iloczyn liczb stojących **na lewo** od `i` razy iloczyn
liczb stojących **na prawo** od `i`. Dla `[2, 3, 4, 5]` i `i = 2`: na lewo `2 · 3 = 6`, na prawo `5`,
więc wynik to `30`. Zero w liście niczego tu nie psuje, bo nic nie dzielisz.

## Podpowiedź 2

Iloczyny „na lewo” policzysz jednym przejściem od początku: trzymaj w zmiennej iloczyn dotychczasowych
liczb i zapisuj go **przed** domnożeniem bieżącej. Iloczyny „na prawo” — tak samo, tylko od końca
(`range(len(numbers) - 1, -1, -1)`). Iloczyn pustego zestawu liczb to 1, więc obie zmienne startują
od 1.

```text
i  numbers[i]  na lewo  na prawo  wynik
0  2           1        60        60
1  3           2        20        40
2  4           6        5         30
3  5           24       1         24
```

## Podpowiedź 3

```python
result = [1] * len(numbers)
left = 1
for i in range(len(numbers)):
    result[i] = left          # iloczyn wszystkiego przed i
    left *= ...
right = 1
for i in range(len(numbers) - 1, -1, -1):
    result[i] *= ...          # dokładamy iloczyn wszystkiego po i
    right *= ...
```
