import logging

import pytest

import solution
from solution import load_orders, parse_order, total_amount

ORDERS = (
    "Anna Nowak;120.50\n"  # linia 1
    "Jan Kowalski;abc\n"  # linia 2 — zła kwota
    "\n"  # linia 3 — pusta, pomijana po cichu
    "Ola;-5\n"  # linia 4 — ujemna kwota
    "  Piotr Zieliński ; 99,90  \n"  # linia 5 — spacje i przecinek dziesiętny
    "bez średnika\n"  # linia 6 — zły format
    "Ewa;0\n"  # linia 7 — zero jest w porządku
)
ORDERS_RESULT = [("Anna Nowak", 120.5), ("Piotr Zieliński", 99.9), ("Ewa", 0.0)]
ORDERS_LOG = [
    ("INFO", "Wczytuję zamówienia z pliku zamowienia.txt"),
    ("DEBUG", "Linia 1: Anna Nowak, 120.50 zł"),
    ("WARNING", "Pominięto linię 2: 'Jan Kowalski;abc'"),
    ("WARNING", "Pominięto linię 4: 'Ola;-5'"),
    ("DEBUG", "Linia 5: Piotr Zieliński, 99.90 zł"),
    ("WARNING", "Pominięto linię 6: 'bez średnika'"),
    ("DEBUG", "Linia 7: Ewa, 0.00 zł"),
    ("INFO", "Wczytano zamówień: 3, pominięto linii: 3"),
]


@pytest.fixture
def orders_file(tmp_path):
    path = tmp_path / "zamowienia.txt"
    path.write_text(ORDERS, encoding="utf-8")
    return path


def log_entries(caplog):
    """Przechwycone wpisy jako lista par (poziom, komunikat)."""
    return [(record.levelname, record.getMessage()) for record in caplog.records]


# --- logger modułu ----------------------------------------------------------


def test_module_has_logger_named_after_module():
    expected = "solution"  # tak nazywa się moduł z Twoim kodem w testach
    result = getattr(solution.logger, "name", None)
    assert result == expected, f"solution.logger.name powinno zwrócić {expected!r}, a zwróciło {result!r}"


# --- parse_order ------------------------------------------------------------


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("Anna Nowak;120.50", ("Anna Nowak", 120.5)),
        (" Jan ; 15,99 ", ("Jan", 15.99)),  # spacje i przecinek dziesiętny
        ("Ewa;0", ("Ewa", 0.0)),
        ("Zażółć Gęślą;1", ("Zażółć Gęślą", 1.0)),
    ],
)
def test_parse_order(line, expected):
    result = parse_order(line)
    assert result == expected, f"parse_order({line!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("line", ["Anna Nowak", "Anna;12;13", ";12", "  ;12", "Anna;", "Anna;abc", "Anna;-1"])
def test_parse_order_rejects_invalid_line(line):
    with pytest.raises(ValueError):
        parse_order(line)


@pytest.mark.parametrize("line", [None, 12.5, ["Anna", 12]])
def test_parse_order_rejects_non_text(line):
    with pytest.raises(TypeError):
        parse_order(line)


# --- load_orders ------------------------------------------------------------


def test_load_orders_returns_valid_orders(orders_file):
    result = load_orders(orders_file)
    assert result == ORDERS_RESULT, f"load_orders('zamowienia.txt') powinno zwrócić {ORDERS_RESULT!r}, a zwróciło {result!r}"


def test_load_orders_logs_every_step(orders_file, caplog):
    caplog.set_level(logging.DEBUG, logger="solution")
    load_orders(orders_file)
    result = log_entries(caplog)
    assert result == ORDERS_LOG, (
        f"caplog.records po load_orders('zamowienia.txt') na poziomie DEBUG powinno zwrócić {ORDERS_LOG!r}, a zwróciło {result!r}"
    )


def test_load_orders_details_are_debug_only(orders_file, caplog):
    caplog.set_level(logging.INFO, logger="solution")  # poziom INFO: wpisy DEBUG nie przechodzą
    load_orders(orders_file)
    expected = [entry for entry in ORDERS_LOG if entry[0] != "DEBUG"]
    result = log_entries(caplog)
    assert result == expected, (
        f"caplog.records po load_orders('zamowienia.txt') na poziomie INFO powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_load_orders_uses_module_logger(orders_file, caplog):
    caplog.set_level(logging.DEBUG)  # łapiemy wszystko, także wpisy z innych loggerów
    load_orders(orders_file)
    expected = ["solution"]
    result = sorted({record.name for record in caplog.records})
    assert result == expected, (
        f"sorted(set(r.name for r in caplog.records)) po load_orders('zamowienia.txt') powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_load_orders_does_not_print(orders_file, capsys):
    orders = load_orders(orders_file)
    assert orders == ORDERS_RESULT, f"load_orders('zamowienia.txt') powinno zwrócić {ORDERS_RESULT!r}, a zwróciło {orders!r}"
    expected = ""  # komunikaty idą do loggera, a nie na ekran
    result = capsys.readouterr().out
    assert result == expected, f"capsys.readouterr().out po load_orders('zamowienia.txt') powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_load_orders_empty_file(tmp_path, caplog):
    caplog.set_level(logging.DEBUG, logger="solution")
    path = tmp_path / "puste.txt"
    path.write_text("", encoding="utf-8")
    result = load_orders(path)
    assert result == [], f"load_orders('puste.txt') powinno zwrócić [], a zwróciło {result!r}"
    expected_log = [
        ("INFO", "Wczytuję zamówienia z pliku puste.txt"),
        ("INFO", "Wczytano zamówień: 0, pominięto linii: 0"),
    ]
    log = log_entries(caplog)
    assert log == expected_log, f"caplog.records po load_orders('puste.txt') powinno zwrócić {expected_log!r}, a zwróciło {log!r}"


def test_load_orders_missing_file(tmp_path, caplog):
    caplog.set_level(logging.DEBUG, logger="solution")
    with pytest.raises(FileNotFoundError):
        load_orders(tmp_path / "brak.txt")
    expected = [("INFO", "Wczytuję zamówienia z pliku brak.txt")]
    result = log_entries(caplog)
    assert result == expected, f"caplog.records po load_orders('brak.txt') powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("path", ["zamowienia.txt", None])
def test_load_orders_rejects_non_path(path):
    with pytest.raises(TypeError):
        load_orders(path)


# --- total_amount -----------------------------------------------------------


def test_total_amount(orders_file):
    expected = 220.4
    result = total_amount(orders_file)
    assert result == pytest.approx(expected), f"total_amount('zamowienia.txt') powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_total_amount_empty_file(tmp_path):
    path = tmp_path / "puste.txt"
    path.write_text("", encoding="utf-8")
    expected = 0.0
    result = total_amount(path)
    assert result == pytest.approx(expected), f"total_amount('puste.txt') powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_total_amount_missing_file_logs_exception(tmp_path, caplog):
    caplog.set_level(logging.DEBUG, logger="solution")
    expected = 0.0
    result = total_amount(tmp_path / "brak.txt")
    assert result == expected, f"total_amount('brak.txt') powinno zwrócić {expected!r}, a zwróciło {result!r}"
    expected_log = [
        ("INFO", "Wczytuję zamówienia z pliku brak.txt"),
        ("ERROR", "Nie można policzyć sumy, brak pliku brak.txt"),
    ]
    log = log_entries(caplog)
    assert log == expected_log, f"caplog.records po total_amount('brak.txt') powinno zwrócić {expected_log!r}, a zwróciło {log!r}"
    # logger.exception() dołącza do wpisu informację o wyjątku (exc_info), logger.error() — nie
    last = caplog.records[-1]
    exception = last.exc_info[0].__name__ if last.exc_info else None
    assert exception == "FileNotFoundError", (
        f"caplog.records[-1].exc_info[0].__name__ po total_amount('brak.txt') powinno zwrócić 'FileNotFoundError', a zwróciło {exception!r}"
    )


def test_total_amount_does_not_hide_type_error():
    with pytest.raises(TypeError):
        total_amount(None)
