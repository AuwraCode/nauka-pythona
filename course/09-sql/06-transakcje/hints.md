## Podpowiedź 1

Zamknij każdą zmianę w `with conn:` (albo `try` / `commit()` / `except` z `rollback()` i `raise`).
Wtedy zarówno udany koniec bloku, jak i Twój własny `raise LookupError(...)` w środku zostawią
bazę w porządku. Typy i kwotę sprawdzaj przed blokiem — dopóki nic nie zmieniasz, nie ma czego cofać.

## Podpowiedź 2

Brak konta rozpoznasz po `cursor.rowcount == 0` po `UPDATE` (w `deposit` wygodne jest też
`RETURNING balance`). Za mało środków zgłosi sama baza: `UPDATE` obciążający konto złamie
`CHECK (balance >= 0)` i rzuci `sqlite3.IntegrityError` — zamień go na `ValueError`.

## Podpowiedź 3

Wydziel funkcję pomocniczą, która wykonuje jeden przelew (dwa `UPDATE` i `INSERT`, zwraca
`lastrowid`), ale **niczego nie zatwierdza**. `transfer` wywołuje ją raz w `with conn:`,
a `transfer_all` — w pętli, wewnątrz jednego `with conn:`. Wywoływanie w pętli gotowej funkcji
`transfer` nie zadziała: każdy przelew zostałby zatwierdzony osobno.
