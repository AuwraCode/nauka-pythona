## Podpowiedź 1

Posortuj przedziały według początku — `sorted(intervals)` porównuje krotki najpierw po pierwszym
elemencie i tworzy nową listę, więc wejście zostaje bez zmian. Po sortowaniu przedział może się
nakładać tylko z **ostatnim** przedziałem, który już jest w wyniku.

## Podpowiedź 2

Idź po posortowanej liście i porównuj początek bieżącego przedziału z końcem ostatniego w wyniku:
jeśli `start <= merged[-1][1]`, zastąp ostatni przedział scalonym — z końcem
`max(stary_koniec, end)`, bo bieżący może leżeć w całości w poprzednim. W przeciwnym razie dopisz
bieżący przedział na koniec wyniku.

## Podpowiedź 3

Wolne okna znajdziesz na scalonych przedziałach. Trzymaj zmienną `current` — chwilę, od której
dzień jest wolny (na początku `day_start`). Dla każdego scalonego `(start, end)`: jeśli
`start > current`, okno `(current, start)` jest wolne; potem `current = end`. Na końcu sprawdź,
czy zostało wolne okno do `day_end`.
