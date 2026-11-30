## Podpowiedź 1

Wyszukiwanie binarne trzyma przedział od `low` do `high`, w którym na pewno leży to, czego szukasz.
W każdym kroku patrzy na środek `middle = (low + high) // 2` i na tej podstawie wyrzuca połowę
przedziału. W obróconej liście co najmniej jedna połowa wokół środka jest zwyczajnie posortowana —
i to wystarczy, żeby wiedzieć, którą połowę odrzucić.

## Podpowiedź 2

`find_rotation`: porównaj `numbers[middle]` z `numbers[high]`. Jeśli środek jest większy, to między
nimi jest „uskok” i minimum leży na prawo od środka (`low = middle + 1`). W przeciwnym razie
od środka do `high` liczby rosną, więc minimum to środek albo coś na lewo od niego
(`high = middle`). Pętla kończy się, gdy `low == high` — to indeks minimum.

`search_rotated`: znając indeks minimum `shift`, udawaj, że lista jest posortowana — `k`-ty
najmniejszy element leży pod indeksem `(shift + k) % len(numbers)`. Zrób zwykłe wyszukiwanie binarne
po `k`, a do listy zaglądaj przez ten przelicznik. Dla `[18, 20, 23, 5, 7, 12]` (`shift = 3`):

```text
k                 0   1   2   3   4   5
prawdziwy indeks  3   4   5   0   1   2
element           5   7   12  18  20  23
```

## Podpowiedź 3

```python
def find_rotation(numbers):
    if not numbers:
        return -1
    low, high = 0, len(numbers) - 1
    while low < high:
        middle = (low + high) // 2
        if numbers[middle] > numbers[high]:
            low = ...
        else:
            high = ...
    return low

# search_rotated: binarnie po k od 0 do n - 1, gdzie element
# to numbers[(shift + k) % n]; trafienie zwraca (shift + k) % n
```
