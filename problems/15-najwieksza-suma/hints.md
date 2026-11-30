## Podpowiedź 1

Pomyśl o najlepszym fragmencie, który **kończy się** na indeksie `i`. Albo przedłuża najlepszy
fragment kończący się na `i - 1`, albo zaczyna się od nowa w `i`. Przedłużanie opłaca się, dopóki
dotychczasowa suma nie jest ujemna — ujemny „bagaż” tylko obniża wynik.

## Podpowiedź 2

Idź raz po liście i trzymaj dwie rzeczy: sumę bieżącego fragmentu razem z jego początkiem oraz
najlepszy wynik do tej pory. Gdy bieżąca suma spadnie poniżej zera, następny element zaczyna nowy
fragment. Przy sumie równej 0 **nie** zaczynaj od nowa — stary początek jest wcześniejszy, a właśnie
on wygrywa remis. Z tego samego powodu rekord zmieniaj tylko przy sumie **większej** od dotychczasowej.

Dla `[4, -6, 3, 5, -2, 4, -9, 1]` (w kroku 2 suma była ujemna, więc fragment zaczyna się od nowa):

```text
indeks  liczba  bieżąca suma  początek  rekord
0       4       4             0         (4, 0, 0)
1       -6      -2            0         (4, 0, 0)
2       3       3             2         (4, 0, 0)
3       5       8             2         (8, 2, 3)
4       -2      6             2         (8, 2, 3)
5       4       10            2         (10, 2, 5)
6       -9      1             2         (10, 2, 5)
7       1       2             2         (10, 2, 5)
```

## Podpowiedź 3

```python
best = (numbers[0], 0, 0)
current_sum, current_start = 0, 0
for index, value in enumerate(numbers):
    if current_sum < 0:
        current_sum, current_start = ...   # nowy fragment od index
    current_sum += value
    if current_sum > best[0]:
        best = ...
return best
```
