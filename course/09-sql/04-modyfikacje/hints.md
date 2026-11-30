## Podpowiedź 1

W `create_schema` wykonaj trzy polecenia: `PRAGMA foreign_keys = ON` i dwa `CREATE TABLE`
przepisane z treści zadania (najpierw `members`, bo `registrations` się do niej odwołuje).
Para „członek + zawody” to osobna linia `UNIQUE (member_id, event)` na końcu listy kolumn.

## Podpowiedź 2

W `add_member` najpierw sprawdź typy, potem znormalizuj wartości (`strip()`, `lower()`) i wykonaj
`INSERT` w bloku `try`. W `except sqlite3.IntegrityError as exc` zgłoś `ValueError(...) from exc`.
Nowe `id` to `cursor.lastrowid` — kursor zwraca `conn.execute(...)`.

## Podpowiedź 3

W `add_points` użyj `UPDATE members SET points = points + ? WHERE id = ?`. Za ujemne saldo
odpowiada `CHECK` — zamień jego `IntegrityError` na `ValueError`. Brak członka rozpoznasz po
`cursor.rowcount == 0` albo po `RETURNING points`, które wtedy nie zwróci wiersza (`fetchone()`
da `None`). W `remove_member` wynik to po prostu porównanie `rowcount` z 1.
