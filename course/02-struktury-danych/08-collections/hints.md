## Podpowiedź 1

W `missing_tiles` zbuduj dwa Countery: jeden z liter wyrazu, drugi z płytek — oba z napisów
zamienionych na małe litery i oczyszczonych ze spacji (`.replace(" ", "")`). Odejmowanie Counterów
zostawia tylko to, czego brakuje; na końcu zamień wynik na słownik przez `dict(...)`.

## Podpowiedź 2

W `index_words` użyj `defaultdict(set)` — zbiór sam pilnuje, żeby numer linii nie powtórzył się
w obrębie jednego słowa. Numery od 1 da `enumerate(lines, start=1)`. Na koniec zbuduj zwykły słownik
dict comprehension: każdy zbiór numerów zamień na `sorted(...)`.

## Podpowiedź 3

W `moving_average` trzymaj ostatnie wartości w `deque(maxlen=window)`: w każdym obrocie dopisz
wartość przez `append`, a gdy `len(okno) == window`, dopisz do wyniku `sum(okno) / window`.
W `summarize` zdefiniuj nad funkcjami `Stats = namedtuple("Stats", [...])`, a w funkcji zwróć
`Stats(...)` z `min`, `max` i średnią `sum(values) / len(values)`.
