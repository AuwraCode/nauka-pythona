## Podpowiedź 1

W `find_user` utwórz własny kursor (`conn.cursor()`), ustaw mu `row_factory = sqlite3.Row`
i wykonaj na nim `SELECT` z `WHERE username = ?`. Gotowy wiersz zamienisz na słownik przez
`dict(row)` — zostaje tylko poprawić typ `"is_admin"` funkcją `bool()`.

## Podpowiedź 2

W `add_users` w pętli tylko sprawdzaj (typy, klucze) i buduj nową listę słowników z kompletem
kluczy — brakujące miasto uzupełnisz przez `user.get("city")`. Dopiero gdy cała lista jest
poprawna, wykonaj jedno `executemany` z placeholderami `:username, :email, :city`, potem
`commit()` i zwróć `cursor.rowcount`.

## Podpowiedź 3

W `search_users` zbuduj wzorzec `%...%` z frazy, w której wcześniej zamienisz `\` na `\\`, `%` na `\%`
i `_` na `\_` (w tej kolejności). W SQL dopisz `ESCAPE '\'` przy obu `LIKE` (zapytanie jako `r"..."`);
jeden nazwany placeholder `:pattern` możesz użyć dwa razy. Kolumnę sortowania wybierz ze słownika
dozwolonych nazw, a dopiero potem wstaw ją f-stringiem do `ORDER BY ..., id`.
