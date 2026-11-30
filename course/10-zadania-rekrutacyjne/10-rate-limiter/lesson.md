# Rate limiter

API chroni się przed nadmiarem ruchu, ograniczając liczbę żądań od jednego klienta — na przykład
najwyżej 3 żądania na 10 sekund. Nadmiarowe żądania dostają odmowę (HTTP 429 Too Many Requests).
Tutaj czas nie płynie sam: każde wywołanie dostaje bieżącą chwilę w argumencie `now`.

## Zadanie

Napisz klasę **`RateLimiter`** z **oknem przesuwnym**:

- **`RateLimiter(limit, window)`** — najwyżej `limit` przyjętych żądań od jednego klienta w każdym
  oknie o długości `window` sekund. `limit` musi być liczbą całkowitą, a `window` liczbą (`int` albo
  `float`) — inny typ → `TypeError`; wartość `<= 0` → `ValueError`.
- **`allow(client_id, now)`** — klient `client_id` wysyła żądanie w chwili `now` (w sekundach).
  Jeśli w oknie `(now - window, now]` ten klient ma mniej niż `limit` przyjętych żądań, zapamiętaj
  żądanie i zwróć `True`; w przeciwnym razie zwróć `False`. Odrzucone żądania nie zajmują limitu.
  Żądanie z chwili `t` przestaje się liczyć dokładnie w chwili `t + window`.
- **`remaining(client_id, now)`** — ile żądań klient mógłby jeszcze wysłać w chwili `now`;
  samo zapytanie nie zapisuje żadnego żądania.

Każdy klient ma osobny limit. Czas nie może się cofać: `now` mniejsze niż w którymkolwiek
wcześniejszym wywołaniu `allow` albo `remaining` (dla dowolnego klienta) → `ValueError`.
Kilka wywołań z tą samą chwilą `now` jest w porządku.

```python
limiter = RateLimiter(limit=2, window=10)
limiter.allow("anna", 0)
# True
limiter.allow("anna", 3)
# True
limiter.allow("anna", 5)
# False — w oknie (-5, 5] są już 2 żądania
limiter.allow("bartek", 5)
# True — każdy klient ma własny limit
limiter.remaining("anna", 9)
# 0
limiter.allow("anna", 10)
# True — żądanie z chwili 0 wypadło z okna (0, 10]
limiter.allow("anna", 12)
# False — w oknie (2, 12] są żądania z chwil 3 i 10
limiter.remaining("anna", 13)
# 1 — w oknie (3, 13] zostało tylko żądanie z chwili 10
```

Na rozmowie oceń, ile pamięci zużywa Twoje rozwiązanie przy wielu klientach.
