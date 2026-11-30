## Podpowiedź 1

Użyj okna przesuwnego `text[left:right + 1]`. Przesuwaj `right` w prawo i dokładaj kolejne znaki,
aż okno zawiera wszystko, czego potrzeba. Wtedy przesuwaj `left` i oddawaj znaki z lewej, dopóki
okno nadal wystarcza — przy każdym takim kroku sprawdź, czy to nie najkrótsze okno do tej pory.
Każdy z dwóch indeksów przechodzi przez napis tylko raz, więc całość to O(n).

## Podpowiedź 2

Sprawdzanie całego Countera w każdym kroku kosztuje tyle, ile jest różnych znaków — da się
szybciej. Trzymaj `need = Counter(letters)` (ilu sztuk znaku jeszcze brakuje w oknie) i jedną
liczbę `missing`: ile znaków, licząc z powtórzeniami, brakuje łącznie. Gdy znak wchodzi do okna,
zmniejsz `need[char]`, a jeśli przed zmniejszeniem było to więcej niż 0, zmniejsz też `missing`.
Wartość ujemna w `need` oznacza nadmiar. Gdy znak wychodzi z lewej, zrób odwrotnie. Okno
wystarcza, gdy `missing == 0`. Pusty `letters` obsłuż osobno, na samym początku.

## Podpowiedź 3

```python
need = Counter(letters)
missing = len(letters)
best_start, best_length = 0, len(text) + 1   # nic jeszcze nie ma
left = 0
for right, char in enumerate(text):
    if need[char] > 0:
        missing -= 1
    need[char] -= 1
    while missing == 0:
        ...  # zapamiętaj okno, jeśli jest krótsze (przy remisie nie)
        ...  # oddaj text[left]: popraw need i missing, potem left += 1
```

Jeśli po pętli `best_length` nadal jest większe niż `len(text)`, żadne okno nie wystarczyło.
