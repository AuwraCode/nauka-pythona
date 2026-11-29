## Podpowiedź 1

W `grade` najpierw odrzuć złe dane (typ, potem zakres), a progi sprawdzaj od najwyższego:
`if points >= 90: return 5.0`, potem `80`, `70`… Dzięki wczesnemu `return` nie potrzebujesz
warunków „od–do” — do kolejnego `if` dochodzą tylko mniejsze wartości.

## Podpowiedź 2

W `years_label` ostatnia cyfra to `years % 10`, a dwie ostatnie — `years % 100`.
Warunek na „lata”: `2 <= years % 10 <= 4 and not 12 <= years % 100 <= 14`.
Przypadek `1` obsłuż osobno, przed tym warunkiem.

## Podpowiedź 3

W `ticket_price` o wyniku decyduje kolejność warunków: najpierw bilet darmowy, potem 50%,
na końcu 30% — wtedy najkorzystniejsza zniżka wygrywa sama.
Do odrzucenia `True`/`False` użyj `isinstance(x, bool)` **przed** `isinstance(x, (int, float))`.
