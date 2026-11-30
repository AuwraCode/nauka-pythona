## Podpowiedź 1

Wspólny początek nie może być dłuższy niż którekolwiek słowo, więc wystarczy sprawdzać kolejne
znaki pierwszego słowa. Porównuj kolumnami: najpierw znak `0` we wszystkich słowach, potem
znak `1` i tak dalej, aż coś się nie zgodzi.

## Podpowiedź 2

Dla pozycji `i` przejdź po wszystkich słowach. Jeśli któreś jest za krótkie (`i >= len(word)`)
albo ma tam inny znak niż pierwsze słowo, wspólny początek to wycinek pierwszego słowa do `i`
— od razu go zwróć. Jeśli pętla dojdzie do końca pierwszego słowa, wynikiem jest całe pierwsze
słowo. Pustą listę obsłuż na samym początku, bo `words[0]` by nie istniało.

## Podpowiedź 3

```python
if not words:
    return ""
first = words[0]
for i in range(len(first)):
    for word in words:
        if ...:              # słowo za krótkie albo inny znak
            return first[:i]
return ...
```
