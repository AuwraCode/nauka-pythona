## Podpowiedź 1

`first_repeated` to prawie wzorzec usuwania duplikatów z lekcji: zbiór `seen` przed pętlą,
a w pętli pytanie „czy ten element już był?”. Różnica: tu odpowiedź „tak” od razu kończy funkcję
przez `return item`. Jeśli pętla dojdzie do końca, nic się nie powtórzyło.

## Podpowiedź 2

W `mutual_friends` zamień obie listy znajomych na zbiory (`set(network[a])`) i weź ich część
wspólną operatorem `&`. Zbiór nie ma kolejności, więc zwróć `sorted(...)` — to od razu lista.

## Podpowiedź 3

W `suggest_friends` zbierz kandydatów w zbiorze: dla każdego znajomego dodaj jego znajomych przez
`candidates |= set(network.get(friend, []))` — `get` z pustą listą obsłuży znajomego bez wpisu.
Potem odejmij obecnych znajomych (`-=`) i usuń samą osobę przez `discard(person)`.
