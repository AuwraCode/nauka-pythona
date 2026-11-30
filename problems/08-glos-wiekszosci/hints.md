## Podpowiedź 1

Policz, ile razy padł każdy głos. Słownik `{głos: liczba}` zrobi to w jednym przejściu
po liście — przez `counts.get(vote, 0) + 1` albo `Counter`. Potem wystarczy sprawdzić,
czy któraś liczba przekracza połowę wszystkich głosów.

## Podpowiedź 2

„Ponad połowę” najprościej sprawdzić bez ułamków: `2 * count > len(votes)`. Dokładnie połowa
nie wystarcza — przy czterech głosach trzeba mieć trzy. Ponad połowę może mieć najwyżej jeden
głos, więc gdy go znajdziesz, od razu go zwróć. Jeśli nikt nie przekroczył połowy (także przy
pustej liście), zwróć `None`.

## Podpowiedź 3

```python
counts = {}
for vote in votes:
    counts[vote] = ...
for vote, count in counts.items():
    if ...:
        return vote
return None
```
