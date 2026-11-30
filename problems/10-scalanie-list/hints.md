## Podpowiedź 1

Najmniejszy element wyniku to mniejszy z pierwszych elementów obu list. Kolejny — znowu
mniejszy z dwóch „czołowych” elementów, które jeszcze nie trafiły do wyniku. Wystarczy
pamiętać, dokąd doszło się w każdej z list.

## Podpowiedź 2

Trzymaj dwa indeksy: `i` w `left` i `j` w `right`. Dopóki obie listy mają jeszcze elementy,
dopisuj do wyniku mniejszy z `left[i]` i `right[j]` i przesuwaj indeks tej listy, z której
pochodził. Gdy jedna lista się skończy, resztę drugiej dopisz w całości — jest już
posortowana. Wycinek `left[i:]` zawsze tworzy nową listę, nawet pustą.

## Podpowiedź 3

```python
merged = []
i, j = 0, 0
while i < len(left) and j < len(right):
    if left[i] <= right[j]:
        ...
    else:
        ...
merged.extend(...)   # reszta left
merged.extend(...)   # reszta right
return merged
```
