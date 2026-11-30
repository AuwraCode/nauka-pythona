# Rozwiązanie wzorcowe — parser logów.
# Każdą linię przetwarzamy raz, więc errors_per_hour działa w O(n) dla n linii,
# a top_ips w O(n) plus wybór n najczęstszych adresów z m różnych (O(m log m)).

import re
from collections import Counter

LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR"}
DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")  # RRRR-MM-DD
TIME_RE = re.compile(r"[0-9]{2}:[0-9]{2}:[0-9]{2}")  # GG:MM:SS


def parse_line(line):
    """Zamienia linię logu na słownik z kluczami date, time, level, ip i message."""
    if not isinstance(line, str):
        raise TypeError(f"line musi być napisem, a jest typu {type(line).__name__}")
    # maxsplit=4: cztery pierwsze pola i reszta linii jako komunikat (ze spacjami w środku).
    parts = line.strip().split(maxsplit=4)
    if len(parts) < 5:
        raise ValueError(f"linia ma za mało pól: {line!r}")
    date, time, level, ip, message = parts
    if not DATE_RE.fullmatch(date):
        raise ValueError(f"niepoprawna data {date!r} — oczekiwano RRRR-MM-DD")
    if not TIME_RE.fullmatch(time):
        raise ValueError(f"niepoprawna godzina {time!r} — oczekiwano GG:MM:SS")
    if level not in LEVELS:
        raise ValueError(f"nieznany poziom {level!r}")
    return {"date": date, "time": time, "level": level, "ip": ip, "message": message}


def _entries(log_text):
    """Słowniki z parse_line dla wszystkich niepustych linii logu."""
    if not isinstance(log_text, str):
        raise TypeError(f"log_text musi być napisem, a jest typu {type(log_text).__name__}")
    return [parse_line(line) for line in log_text.splitlines() if line.strip()]


def errors_per_hour(log_text):
    """Zwraca {"RRRR-MM-DD GG:00": liczba linii ERROR w tej godzinie}."""
    counts = Counter()
    for entry in _entries(log_text):
        if entry["level"] == "ERROR":
            counts[f"{entry['date']} {entry['time'][:2]}:00"] += 1
    return dict(counts)


def top_ips(log_text, n):
    """Zwraca n najaktywniejszych adresów IP jako krotki (ip, liczba linii)."""
    if not isinstance(n, int):
        raise TypeError(f"n musi być liczbą całkowitą, a jest typu {type(n).__name__}")
    if n < 0:
        raise ValueError(f"n nie może być ujemne, a jest {n}")
    counts = Counter(entry["ip"] for entry in _entries(log_text))
    # Counter pamięta kolejność wstawiania, a most_common przy remisie jej nie zmienia —
    # adresy z tą samą liczbą zostają w kolejności pierwszego wystąpienia w logu.
    return counts.most_common(n)
