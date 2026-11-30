# 09 — SQL: SQLite i PostgreSQL

Zapytania SQL i praca z bazą z poziomu Pythona. Zadania korzystają z SQLite z biblioteki
standardowej (`sqlite3`, baza w pamięci). Ostatnia lekcja pokazuje PostgreSQL uruchamiany
w kontenerze (Docker Desktop, OrbStack albo Docker Engine), a jej zadanie sprawdza przenośny
kod bez działającego serwera.

## Lekcje

1. `01-select` — `SELECT`, `WHERE`, `ORDER BY`, `LIMIT`, `NULL`; `sqlite3` w pigułce (katalog książek)
2. `02-agregacje` — `COUNT`, `SUM`, `AVG`, `GROUP BY`, `HAVING`, agregaty na pustym zbiorze (statystyki sklepu)
3. `03-join` — `INNER JOIN`, `LEFT JOIN`, warunek w `ON` a w `WHERE`, relacja wiele do wielu (biblioteka)
4. `04-modyfikacje` — `INSERT`, `UPDATE`, `DELETE`, `RETURNING`, ograniczenia (`NOT NULL`, `UNIQUE`, `CHECK`, klucze obce, `ON DELETE CASCADE`), `IntegrityError` (klub biegacza)
5. `05-sqlite3-w-pythonie` — kursor, placeholdery `?` i `:nazwa`, `executemany`, `row_factory`, SQL injection, białe listy kolumn, `LIKE ... ESCAPE` (katalog użytkowników)
6. `06-transakcje` — `commit`, `rollback`, `with conn:`, atomowość operacji (przelewy bankowe)
7. `07-indeksy` — `CREATE INDEX`, indeksy wielokolumnowe, `EXPLAIN QUERY PLAN`, zapytania korzystające z indeksu (sklep)
8. `08-postgres` — PostgreSQL w kontenerze (`docker compose`), `psycopg`, różnice względem SQLite, DB-API, przenośne zapytania (`%s`, `RETURNING`, `ON CONFLICT`)
