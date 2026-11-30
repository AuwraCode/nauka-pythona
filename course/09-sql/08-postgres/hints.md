## Podpowiedź 1

`adapt_query` to pętla po znakach z flagą `in_literal`, którą przełączasz przy każdym apostrofie.
Dla `"qmark"` zwróć zapytanie od razu. Dla `"format"` dokładaj do listy: `"%%"` za każde `%`,
`"%s"` za `?` poza napisem i sam znak w pozostałych przypadkach — na końcu `"".join(...)`.
Zauważ, że `''` przełącza flagę dwa razy, więc nie wymaga osobnej obsługi.

## Podpowiedź 2

W pozostałych funkcjach pisz SQL raz, z `?`, i przepuszczaj go przez `adapt_query(sql, paramstyle)`
— wtedy nieznany `paramstyle` sam da `ValueError`, zanim cokolwiek trafi do bazy. Kursor otwieraj
przez `with closing(conn.cursor()) as cursor:`, a `execute()` i `fetchone()` wywołuj w osobnych
linijkach.

## Podpowiedź 3

Id nowego zadania odbierzesz z `INSERT ... RETURNING id` przez `cursor.fetchone()`. W
`get_or_create_tag` użyj `ON CONFLICT (name) DO UPDATE SET name = excluded.name RETURNING id` —
`DO NOTHING` nie zwróciłoby wiersza dla istniejącego tagu. W `open_tasks` warunek `done = ?`
z parametrem `False` działa w obu bazach (w SQLite to 0, w PostgreSQL — `false`).
