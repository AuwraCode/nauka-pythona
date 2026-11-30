## Podpowiedź 1

Każda funkcja ma ten sam schemat: sprawdź typ argumentu (`isinstance`), wykonaj jedno zapytanie
przez `conn.execute(sql, (wartość,))` i zwróć `fetchall()`. Tam, gdzie wynik ma być listą napisów,
wyciągnij pierwszy element z każdej krotki: `[row[0] for row in rows]`.

## Podpowiedź 2

Remisy rozstrzygasz drugą kolumną w `ORDER BY`, np. `ORDER BY year, title`. Najwyższe oceny
dostaniesz przez `ORDER BY rating DESC`, a liczbę wierszy ograniczysz przez `LIMIT ?`.
Książki bez oceny odrzuć warunkiem `IS NOT NULL` — porównanie `= NULL` nie działa.

## Podpowiedź 3

„Zawiera frazę” to wzorzec z `%` po obu stronach. Zbuduj go w Pythonie jako **wartość parametru**
(`f"%{phrase}%"`) i przekaż przez `WHERE title LIKE ?`. Ujemne `n` sprawdź, zanim wykonasz
zapytanie — `LIMIT -1` zwróciłby wszystkie wiersze. Pamiętaj, że `isinstance(True, int)` to `True`,
więc `bool` trzeba odrzucić osobnym warunkiem.
