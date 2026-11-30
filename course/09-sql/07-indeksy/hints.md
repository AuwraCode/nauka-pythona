## Podpowiedź 1

`query_plan` to jedno zapytanie: `"EXPLAIN QUERY PLAN " + sql` z tymi samymi parametrami i lista
czwartych elementów z każdego wiersza wyniku. `create_indexes` to trzy polecenia
`CREATE [UNIQUE] INDEX IF NOT EXISTS nazwa ON tabela (kolumny)`.

## Podpowiedź 2

W `used_indexes` przejdź po opisach z `query_plan` i szukaj fragmentów `"USING INDEX "`
oraz `"USING COVERING INDEX "` — nazwa to pierwsze słowo zaraz po nich (`split()`), albo użyj
wyrażenia regularnego `r"USING (?:COVERING )?INDEX (\w+)"` z modułu `re`. Nazwy zbieraj w zbiorze,
a na końcu zwróć `sorted(...)`. Szukanie samego słowa `"INDEX"` złapie też `INDEX 1` i indeksy `AUTOMATIC`.

## Podpowiedź 3

W `orders_in_month` policz w Pythonie dwie daty: początek miesiąca (`f"{year:04d}-{month:02d}-01"`)
i początek **następnego** miesiąca (po grudniu — 1 stycznia kolejnego roku). Warunek to
`status = ? AND created_at >= ? AND created_at < ?` — bez `strftime`, `substr` ani `LIKE`
na kolumnie `created_at`.
