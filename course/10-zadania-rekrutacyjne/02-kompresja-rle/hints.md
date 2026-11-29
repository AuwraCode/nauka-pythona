## Podpowiedź 1

Przy kodowaniu idź po tekście i pamiętaj bieżący znak oraz długość jego serii. Gdy trafisz na inny
znak (albo dojdziesz do końca tekstu), dopisz do wyniku znak i licznik i zacznij nową serię.
Nie zapomnij o ostatniej serii po wyjściu z pętli.

## Podpowiedź 2

Przy dekodowaniu przesuwaj indeks w pętli `while`: weź znak, a potem zbieraj kolejne znaki, dopóki
są cyframi. `int("12")` zamieni zebrane cyfry na liczbę, a `char * count` powieli znak.

## Podpowiedź 3

Błędy formatu przy dekodowaniu wychodzą w trzech miejscach: znak, który powinien być „literą”,
jest cyfrą; po znaku nie ma żadnej cyfry; zebrany licznik wynosi 0. Każde z nich to `ValueError`.
