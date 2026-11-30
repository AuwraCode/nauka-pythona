## Podpowiedź 1

Dla liczby `numbers[j]` szukasz wcześniejszego **dopełnienia** `target - numbers[j]`. Zamiast
przeszukiwać listę od nowa (to daje O(n²)), zapamiętuj odwiedzone liczby w słowniku — sprawdzenie
`klucz in słownik` trwa średnio O(1).

## Podpowiedź 2

W `two_sum` idź po liście raz z `enumerate` i trzymaj słownik `wartość -> indeks`. Najpierw sprawdź,
czy dopełnienie bieżącej liczby już jest w słowniku (wtedy masz parę z najmniejszym `j`), a dopiero
potem dopisz bieżącą liczbę — tak nie połączysz elementu z samym sobą. Zapisuj tylko **pierwszy**
indeks danej wartości (`setdefault`), żeby dostać najmniejsze `i`.

## Podpowiedź 3

W `count_pairs` zamiast indeksów trzymaj liczbę wystąpień (`collections.Counter`): bieżąca liczba
tworzy parę z każdym wcześniejszym wystąpieniem dopełnienia, więc do wyniku dodaj
`seen[target - number]`, a potem zwiększ `seen[number]`.
