# Parser logów

Serwer zapisuje każde zdarzenie w osobnej linii logu:

```
2026-11-29 14:03:27 ERROR 192.168.0.12 Brak połączenia z bazą
```

Kolejne pola, rozdzielone spacjami, to: data `RRRR-MM-DD`, godzina `GG:MM:SS`, poziom (`DEBUG`,
`INFO`, `WARNING` albo `ERROR`), adres IP klienta i komunikat, który może zawierać spacje.
Na rozmowie dostajesz fragment takiego logu i dwa pytania: w których godzinach było najwięcej
błędów i które adresy wysyłają najwięcej żądań?

## Zadanie

1. **`parse_line(line)`** — zamienia linię na słownik z kluczami `"date"`, `"time"`, `"level"`,
   `"ip"` i `"message"`:

   ```python
   parse_line(
       "2026-11-29 14:03:27 ERROR 192.168.0.12 Brak połączenia z bazą"
   )
   # {"date": "2026-11-29", "time": "14:03:27", "level": "ERROR",
   #  "ip": "192.168.0.12", "message": "Brak połączenia z bazą"}
   ```

   - białe znaki na początku i na końcu linii (np. końcowe `"\n"`) pomiń;
   - adres IP to dowolny napis bez spacji — nie sprawdzaj jego formatu;
   - `ValueError` zgłoś, gdy linia ma mniej niż pięć pól, gdy data nie ma postaci `RRRR-MM-DD`
     (same cyfry), gdy godzina nie ma postaci `GG:MM:SS` albo gdy poziom jest spoza listy
     (wielkość liter ma znaczenie: `error` to błąd formatu).
2. **`errors_per_hour(log_text)`** — liczba linii z poziomem `ERROR` w każdej godzinie, jako słownik
   `{"RRRR-MM-DD GG:00": liczba}`. Godziny bez błędów nie występują w wyniku.
3. **`top_ips(log_text, n)`** — `n` adresów IP z największą liczbą linii (dowolnego poziomu) jako
   lista krotek `(ip, liczba)`, od największej liczby. Adresy o tej samej liczbie linii ustaw
   w kolejności pierwszego wystąpienia w logu. Gdy adresów jest mniej niż `n`, zwróć wszystkie;
   `n == 0` → `[]`; ujemne `n` → `ValueError`.

`log_text` to cały log w jednym napisie, linie rozdziela `"\n"`. Puste linie (także złożone z samych
spacji) pomijaj, a każda inna linia w złym formacie → `ValueError`, tak samo jak w `parse_line`.
Pusty log → `{}` i `[]`.

```python
LOG = """\
2026-11-29 13:58:02 INFO 10.0.0.5 GET /api/users
2026-11-29 14:03:27 ERROR 192.168.0.12 Brak połączenia z bazą
2026-11-29 14:15:40 WARNING 10.0.0.5 Wolne zapytanie: 2.3 s
2026-11-29 14:21:09 ERROR 10.0.0.5 Timeout po 30 s
2026-11-29 15:00:00 ERROR 192.168.0.12 Brak połączenia z bazą
2026-11-29 15:42:13 INFO 10.0.0.7 GET /health
"""
errors_per_hour(LOG)  # {"2026-11-29 14:00": 2, "2026-11-29 15:00": 1}
top_ips(LOG, 2)       # [("10.0.0.5", 3), ("192.168.0.12", 2)]
```

`TypeError` zgłoś, gdy `line` albo `log_text` nie jest napisem albo `n` nie jest liczbą całkowitą.
