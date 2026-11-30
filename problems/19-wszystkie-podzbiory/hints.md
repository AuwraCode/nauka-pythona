## Podpowiedź 1

Buduj podzbiory warstwami, według długości — to pomysł nawrotów: rozwiązanie rośnie krok po kroku,
po jednym elemencie. Z każdego podzbioru długości `k` powstają podzbiory długości `k + 1` przez
dołożenie jednego elementu, który stoi w `items` **dalej** niż ostatni już wybrany. Dzięki temu każdy
podzbiór powstaje dokładnie raz, a elementy zachowują kolejność z `items`.

## Podpowiedź 2

Pracuj na pozycjach, nie na wartościach — wtedy powtórzenia w `items` niczego nie psują. Warstwa to
lista list indeksów; dla trzech elementów kolejne warstwy wyglądają tak:

```text
długość 0: [[]]
długość 1: [[0], [1], [2]]
długość 2: [[0, 1], [0, 2], [1, 2]]
długość 3: [[0, 1, 2]]
```

Jeśli rozszerzasz podzbiory poprzedniej warstwy po kolei, a dokładane indeksy rosną, nowa warstwa
od razu wychodzi w wymaganej kolejności. Na koniec zamień indeksy na elementy:
`[items[i] for i in positions]`.

## Podpowiedź 3

```python
level = [[]]          # podzbiory bieżącej długości jako listy indeksów
result = [[]]
for _ in range(len(items)):
    next_level = []
    for positions in level:
        first_free = positions[-1] + 1 if positions else 0
        for position in range(first_free, len(items)):
            next_level.append(...)
    for positions in next_level:
        result.append(...)
    level = next_level
```
