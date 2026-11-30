import pytest

from solution import errors_per_hour, parse_line, top_ips

# Testy z @pytest.mark.public to jawne przykłady z treści zadania — w Livecodingu można je
# uruchamiać w trakcie. Pozostałe (ukryte) sprawdza dopiero zatwierdzenie.

LOG = """\
2026-11-29 13:58:02 INFO 10.0.0.5 GET /api/users
2026-11-29 14:03:27 ERROR 192.168.0.12 Brak połączenia z bazą
2026-11-29 14:15:40 WARNING 10.0.0.5 Wolne zapytanie: 2.3 s
2026-11-29 14:21:09 ERROR 10.0.0.5 Timeout po 30 s
2026-11-29 15:00:00 ERROR 192.168.0.12 Brak połączenia z bazą
2026-11-29 15:42:13 INFO 10.0.0.7 GET /health
"""

# Błędy na przełomie dni — każda godzina każdego dnia to osobny klucz.
MIDNIGHT_LOG = (
    "2026-11-29 23:59:59 ERROR 10.0.0.1 a\n"
    "2026-11-30 00:00:01 ERROR 10.0.0.2 b\n"
    "2026-11-30 00:59:59 ERROR 10.0.0.1 c\n"
)

# Puste linie i linie z samych spacji, bez "\n" na końcu.
BLANK_LINES_LOG = "\n2026-11-29 10:00:00 ERROR 10.0.0.1 a\n   \n\n2026-11-29 10:15:00 ERROR 10.0.0.1 b"

# Bez błędów, a 10.0.0.9 i 10.0.0.3 mają po dwie linie (10.0.0.9 pojawia się pierwszy).
TIES_LOG = (
    "2026-11-29 10:00:00 INFO 10.0.0.9 a\n"
    "2026-11-29 10:00:01 INFO 10.0.0.3 b\n"
    "2026-11-29 10:00:02 INFO 10.0.0.3 c\n"
    "2026-11-29 10:00:03 INFO 10.0.0.9 d\n"
    "2026-11-29 10:00:04 INFO 10.0.0.1 e\n"
)

BROKEN_LOG = "2026-11-29 10:00:00 INFO 10.0.0.1 a\nto nie jest linia logu\n"


def big_log():
    """1000 linii: co trzecia to ERROR, godziny 00–09, 20 adresów IP po 50 linii każdy."""
    lines = []
    for i in range(1000):
        level = ("ERROR", "INFO", "WARNING")[i % 3]
        time = f"{i // 100:02d}:{i % 60:02d}:{i * 7 % 60:02d}"
        lines.append(f"2026-11-29 {time} {level} 10.0.{i % 4}.{i % 5} zdarzenie {i}")
    return "\n".join(lines)


@pytest.mark.public
def test_example_parse_line():
    line = "2026-11-29 14:03:27 ERROR 192.168.0.12 Brak połączenia z bazą"
    expected = {
        "date": "2026-11-29",
        "time": "14:03:27",
        "level": "ERROR",
        "ip": "192.168.0.12",
        "message": "Brak połączenia z bazą",
    }
    result = parse_line(line)
    assert result == expected, f"parse_line({line!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.public
def test_example_errors_per_hour():
    expected = {"2026-11-29 14:00": 2, "2026-11-29 15:00": 1}
    result = errors_per_hour(LOG)
    assert result == expected, f"errors_per_hour(LOG) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.public
def test_example_top_ips():
    expected = [("10.0.0.5", 3), ("192.168.0.12", 2)]
    result = top_ips(LOG, 2)
    assert result == expected, f"top_ips(LOG, 2) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        (
            "  2026-11-29 08:00:00 DEBUG 127.0.0.1 Start serwera  \n",  # białe znaki na brzegach
            {"date": "2026-11-29", "time": "08:00:00", "level": "DEBUG", "ip": "127.0.0.1", "message": "Start serwera"},
        ),
        (
            "2026-11-30 23:59:59 WARNING 10.1.2.3 Dysk zapełniony w 91%: /var/log",
            {
                "date": "2026-11-30",
                "time": "23:59:59",
                "level": "WARNING",
                "ip": "10.1.2.3",
                "message": "Dysk zapełniony w 91%: /var/log",
            },
        ),
        (
            "2026-11-29 14:03:27 INFO 10.0.0.1 ok",  # komunikat z jednego słowa
            {"date": "2026-11-29", "time": "14:03:27", "level": "INFO", "ip": "10.0.0.1", "message": "ok"},
        ),
    ],
)
def test_parse_line(line, expected):
    result = parse_line(line)
    assert result == expected, f"parse_line({line!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    "line",
    [
        "",
        "   ",
        "2026-11-29 14:03:27 ERROR 192.168.0.12",  # brak komunikatu
        "2026-11-29 14:03:27 FATAL 10.0.0.1 x",  # nieznany poziom
        "2026-11-29 14:03:27 error 10.0.0.1 x",  # poziom małymi literami
        "29.11.2026 14:03:27 INFO 10.0.0.1 x",  # zły format daty
        "2026-11-29 14:03 INFO 10.0.0.1 x",  # godzina bez sekund
        "Brak połączenia z bazą danych w ogóle",
    ],
)
def test_parse_line_rejects_invalid_format(line):
    with pytest.raises(ValueError):
        parse_line(line)


@pytest.mark.parametrize("line", [None, 123])
def test_parse_line_rejects_non_text(line):
    with pytest.raises(TypeError):
        parse_line(line)


@pytest.mark.parametrize(
    ("log_name", "log_text", "expected"),
    [
        ("''", "", {}),
        ("TIES_LOG", TIES_LOG, {}),  # same INFO — brak błędów
        ("MIDNIGHT_LOG", MIDNIGHT_LOG, {"2026-11-29 23:00": 1, "2026-11-30 00:00": 2}),
        ("BLANK_LINES_LOG", BLANK_LINES_LOG, {"2026-11-29 10:00": 2}),
    ],
)
def test_errors_per_hour(log_name, log_text, expected):
    result = errors_per_hour(log_text)
    assert result == expected, f"errors_per_hour({log_name}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("log_name", "log_text", "n", "expected"),
    [
        ("LOG", LOG, 0, []),
        ("LOG", LOG, 10, [("10.0.0.5", 3), ("192.168.0.12", 2), ("10.0.0.7", 1)]),  # mniej adresów niż n
        ("''", "", 2, []),
        ("TIES_LOG", TIES_LOG, 2, [("10.0.0.9", 2), ("10.0.0.3", 2)]),  # remis: kolejność z logu
        ("TIES_LOG", TIES_LOG, 3, [("10.0.0.9", 2), ("10.0.0.3", 2), ("10.0.0.1", 1)]),
        ("MIDNIGHT_LOG", MIDNIGHT_LOG, 2, [("10.0.0.1", 2), ("10.0.0.2", 1)]),
        ("BLANK_LINES_LOG", BLANK_LINES_LOG, 2, [("10.0.0.1", 2)]),
    ],
)
def test_top_ips(log_name, log_text, n, expected):
    result = top_ips(log_text, n)
    assert result == expected, f"top_ips({log_name}, {n!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_errors_per_hour_big_log():
    expected = {
        "2026-11-29 00:00": 34,
        "2026-11-29 01:00": 33,
        "2026-11-29 02:00": 33,
        "2026-11-29 03:00": 34,
        "2026-11-29 04:00": 33,
        "2026-11-29 05:00": 33,
        "2026-11-29 06:00": 34,
        "2026-11-29 07:00": 33,
        "2026-11-29 08:00": 33,
        "2026-11-29 09:00": 34,
    }
    result = errors_per_hour(big_log())
    assert result == expected, f"errors_per_hour(big_log()) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_top_ips_big_log():
    # Wszystkie 20 adresów ma po 50 linii, więc decyduje kolejność pierwszego wystąpienia.
    expected = [("10.0.0.0", 50), ("10.0.1.1", 50), ("10.0.2.2", 50)]
    result = top_ips(big_log(), 3)
    assert result == expected, f"top_ips(big_log(), 3) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_broken_line_in_log_raises_value_error():
    with pytest.raises(ValueError):
        errors_per_hour(BROKEN_LOG)
    with pytest.raises(ValueError):
        top_ips(BROKEN_LOG, 2)


def test_top_ips_rejects_negative_n():
    with pytest.raises(ValueError):
        top_ips(LOG, -1)


@pytest.mark.parametrize("n", ["2", None, 1.5])
def test_top_ips_rejects_non_integer_n(n):
    with pytest.raises(TypeError):
        top_ips(LOG, n)


@pytest.mark.parametrize("log_text", [None, LOG.splitlines()])
def test_log_functions_reject_non_text(log_text):
    with pytest.raises(TypeError):
        errors_per_hour(log_text)
    with pytest.raises(TypeError):
        top_ips(log_text, 2)
