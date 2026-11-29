## Podpowiedź 1

Warunek roku przestępnego przepisz z treści zadania kawałek po kawałku: „dzieli się przez 4” to
`year % 4 == 0`, „nie dzieli się przez 100” to `year % 100 != 0`. Połącz je przez `and` i `or`,
a nawiasami pokaż, co ma się policzyć najpierw.

## Podpowiedź 2

W `format_duration`: godziny to `seconds // 3600`, a z reszty `seconds % 3600` wyciągniesz
minuty (`// 60`) i sekundy (`% 60`). Dwucyfrowy zapis daje f-string `{minutes:02}`.

## Podpowiedź 3

Każdą funkcję zacznij od sprawdzenia danych, np. `if not isinstance(seconds, int): raise TypeError(...)`
albo `if people < 1: raise ValueError(...)` — zanim cokolwiek podzielisz.
W `clamp`: `max(value, low)` podnosi za małą wartość, a `min(..., high)` obcina za dużą.
