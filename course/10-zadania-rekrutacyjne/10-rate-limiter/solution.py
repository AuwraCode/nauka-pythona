# Rozwiązanie wzorcowe — rate limiter z oknem przesuwnym.
# Każdy klient ma kolejkę (deque) chwil przyjętych żądań. Przeterminowane żądania zdejmujemy
# z początku kolejki, więc kolejka ma najwyżej `limit` elementów: allow i remaining działają
# w czasie O(1) zamortyzowanym, a pamięć to O(liczba klientów · limit).

from collections import deque


class RateLimiter:
    """Najwyżej `limit` przyjętych żądań od jednego klienta w każdym oknie `window` sekund."""

    def __init__(self, limit, window):
        if not isinstance(limit, int):
            raise TypeError(f"limit musi być liczbą całkowitą, a jest typu {type(limit).__name__}")
        if not isinstance(window, (int, float)):
            raise TypeError(f"window musi być liczbą, a jest typu {type(window).__name__}")
        if limit <= 0 or window <= 0:
            raise ValueError("limit i window muszą być większe od zera")
        self.limit = limit
        self.window = window
        self._requests = {}  # client_id -> deque chwil przyjętych żądań, rosnąco
        self._last_now = None  # najpóźniejsza chwila, o którą już pytano

    def _advance(self, now):
        """Pilnuje, żeby czas się nie cofał."""
        if self._last_now is not None and now < self._last_now:
            raise ValueError(f"czas nie może się cofać: {now} < {self._last_now}")
        self._last_now = now

    def _active(self, client_id, now):
        """Kolejka żądań klienta bez tych, które wypadły z okna (now - window, now]."""
        requests = self._requests.setdefault(client_id, deque())
        # Żądanie z chwili t liczy się, dopóki now - t < window.
        while requests and now - requests[0] >= self.window:
            requests.popleft()
        return requests

    def allow(self, client_id, now):
        """True i zapamiętanie żądania, jeśli klient mieści się w limicie; inaczej False."""
        self._advance(now)
        requests = self._active(client_id, now)
        if len(requests) >= self.limit:
            return False  # odrzuconego żądania nie zapisujemy — nie zajmuje limitu
        requests.append(now)
        return True

    def remaining(self, client_id, now):
        """Ile żądań klient mógłby jeszcze wysłać w chwili now (bez zapisywania żądania)."""
        self._advance(now)
        return self.limit - len(self._active(client_id, now))
