# Zadanie rekrutacyjne: rate limiter — uzupełnij metody oznaczone TODO.


class RateLimiter:
    """Najwyżej `limit` przyjętych żądań od jednego klienta w każdym oknie `window` sekund."""

    def __init__(self, limit, window):
        """TypeError dla złego typu, ValueError dla limit <= 0 albo window <= 0."""
        # TODO
        pass

    def allow(self, client_id, now):
        """True (i zapamiętanie żądania), jeśli klient mieści się w limicie w chwili now; inaczej False."""
        # TODO
        pass

    def remaining(self, client_id, now):
        """Ile żądań klient mógłby jeszcze wysłać w chwili now (bez zapisywania żądania)."""
        # TODO
        pass
