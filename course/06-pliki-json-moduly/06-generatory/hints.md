## Podpowiedź 1

Każda z trzech funkcji ma ten sam szkielet: sprawdzenie argumentów, pętla `for` i `yield` w środku —
żadnej listy z wynikami i żadnego `return` z wartością. W `read_lines` pętla idzie po otwartym pliku
(`with open(path, encoding="utf-8") as file:` i `for line in file:`), a każdą linię najpierw zamień przez
`line.rstrip()`. Jeśli coś zostało, oddaj to przez `yield`.

## Podpowiedź 2

W `filter_level` sprawdź `level` przed pętlą: najpierw typ (`isinstance(level, str)`), potem
`level not in LEVELS`. W pętli podziel linię przez `line.split()` (pola rozdzielone białymi znakami)
i oddaj ją, gdy `len(parts) >= 3 and parts[2] == level`. Pętla po `lines` sama pobiera po jednym
elemencie, więc wystarczy, że nie zamienisz `lines` na listę.

## Podpowiedź 3

W `batched` trzymaj bieżącą paczkę w liście. W każdym obrocie najpierw `batch.append(item)`, a dopiero
potem sprawdź `if len(batch) == size:` — wtedy `yield batch` i `batch = []` (nowa lista, nie `clear()`,
bo oddana paczka nie może się potem zmienić). Po pętli oddaj resztkę, jeśli nie jest pusta.
