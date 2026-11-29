# 09 — SQL: SQLite i PostgreSQL

Zapytania SQL i praca z bazą z poziomu Pythona. Zadania korzystają z SQLite z biblioteki
standardowej (`sqlite3`, baza w pamięci). Ostatnia lekcja pokazuje PostgreSQL uruchamiany
w kontenerze (OrbStack).

## Planowane lekcje

1. `01-select` — `SELECT`, `WHERE`, `ORDER BY`, `LIMIT`
2. `02-agregacje` — `COUNT`, `SUM`, `AVG`, `GROUP BY`, `HAVING`
3. `03-join` — `INNER JOIN`, `LEFT JOIN`, relacje między tabelami
4. `04-modyfikacje` — `INSERT`, `UPDATE`, `DELETE`, ograniczenia (`NOT NULL`, `UNIQUE`, klucze obce)
5. `05-sqlite3-w-pythonie` — połączenie, kursor, zapytania parametryzowane i SQL injection
6. `06-transakcje` — `commit`, `rollback`, atomowość operacji
7. `07-indeksy` — indeksy i `EXPLAIN QUERY PLAN`
8. `08-postgres` — PostgreSQL w kontenerze, `psycopg`, różnice względem SQLite
