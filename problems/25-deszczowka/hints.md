## Podpowiedź 1

Licz wodę osobno nad każdą kolumną: sięga do `min(najwyższa po lewej, najwyższa po prawej)`,
a od tego poziomu odejmujesz wysokość samej kolumny. Najprościej przygotować dwie listy maksimów —
od lewego brzegu do każdego indeksu i od prawego. To działa w O(n), ale zajmuje O(n) pamięci.

## Podpowiedź 2

Bez list obejdziesz się, idąc dwoma wskaźnikami od brzegów do środka i pamiętając `left_max`
oraz `right_max` — najwyższe kolumny minięte z każdej strony. Przesuwaj zawsze wskaźnik stojący
przy niższej z dwóch kolumn. Po drugiej stronie stoi wtedy ściana co najmniej tak wysoka jak
wszystko, co ten wskaźnik już minął, więc woda nad jego kolumną sięga do maksimum z jego strony.

## Podpowiedź 3

```python
left, right = 0, len(heights) - 1
left_max = right_max = water = 0
while left < right:
    if heights[left] < heights[right]:
        left_max = max(left_max, heights[left])
        water += ...          # ile wody stoi nad kolumną left?
        left += 1
    else:
        ...                   # to samo po prawej stronie
return water
```
