"""Sprawdzarka lekcji „Mockowanie”.

Plik ucznia (solution.py) uruchamiamy pytesterem jako test_student.py obok modułu target:
z poprawną implementacją testy mają przejść, a każdą zepsutą musi oblać co najmniej jeden test.
W target prawdziwe send_sms zawsze zgłasza ConnectionError, a today() zwraca dzisiejszą datę —
deterministycznie przechodzą więc tylko testy, które podmieniają obie funkcje.
"""

import re
import sys
import textwrap
import types
from pathlib import Path

import pytest

CORRECT = '''\
import datetime


def today():
    return datetime.date.today()


def send_sms(phone, text):
    raise ConnectionError("brak połączenia z bramką SMS — w testach podmień target.send_sms")


def remind_unpaid(invoices):
    tomorrow = today() + datetime.timedelta(days=1)
    reminded = []
    for invoice in invoices:
        if invoice["paid"] or invoice["due"] != tomorrow:
            continue
        try:
            send_sms(invoice["phone"], f"Jutro mija termin płatności faktury {invoice['number']}.")
        except ConnectionError:
            continue  # bramka nie odpowiada — przypomnienie pójdzie przy następnym uruchomieniu
        reminded.append(invoice["number"])
    return reminded
'''


def mutant(*changes):
    """Poprawna implementacja z celowymi zmianami: mutant(stary, nowy, stary2, nowy2, ...)."""
    source = CORRECT
    for old, new in zip(changes[::2], changes[1::2], strict=True):
        assert old in source, f"nie ma takiego fragmentu: {old!r}"
        source = source.replace(old, new)
    return source


SEND = "send_sms(invoice[\"phone\"], f\"Jutro mija termin płatności faktury {invoice['number']}.\")"
SEND_AND_APPEND = f'''\
        try:
            {SEND}
        except ConnectionError:
            continue  # bramka nie odpowiada — przypomnienie pójdzie przy następnym uruchomieniu
        reminded.append(invoice["number"])
'''

BUGS = {
    "przypomina o fakturach już opłaconych": mutant(
        'if invoice["paid"] or invoice["due"] != tomorrow:', 'if invoice["due"] != tomorrow:'
    ),
    "przypomina też o fakturach, których termin już minął": mutant(
        'invoice["due"] != tomorrow', 'invoice["due"] > tomorrow'
    ),
    "liczy „jutro” od zegara systemowego zamiast od today()": mutant(
        "tomorrow = today() +", "tomorrow = datetime.date.today() +"
    ),
    "zamienia kolejność argumentów send_sms": mutant(
        SEND, "send_sms(f\"Jutro mija termin płatności faktury {invoice['number']}.\", invoice[\"phone\"])"
    ),
    "błąd bramki przerywa wysyłkę pozostałych SMS-ów": mutant(
        SEND_AND_APPEND, f'        {SEND}\n        reminded.append(invoice["number"])\n'
    ),
    "faktura z nieudanym SMS-em trafia do wyniku": mutant(
        SEND_AND_APPEND,
        f'        reminded.append(invoice["number"])\n        try:\n            {SEND}\n'
        "        except ConnectionError:\n            continue\n",
    ),
    "przypomina tylko o pierwszej fakturze z listy": mutant(
        '        reminded.append(invoice["number"])\n    return reminded',
        '        reminded.append(invoice["number"])\n        return reminded\n    return reminded',
    ),
}

MIN_TESTS = 5
STUDENT = Path("solution.py").read_text(encoding="utf-8")  # Twój plik z testami


def load(source):
    """Wykonuje kod implementacji i zwraca go jako moduł target."""
    module = types.ModuleType("target")
    exec(source, module.__dict__)
    return module


def run_student_tests(pytester, implementation):
    """Uruchamia Twoje testy na podanej implementacji modułu target."""
    (pytester.path / "target.py").write_text(implementation, encoding="utf-8")
    (pytester.path / "test_student.py").write_text(STUDENT, encoding="utf-8")
    passed, _, failed = pytester.inline_run("-p", "no:cacheprovider", "-q").listoutcomes()
    return passed, failed


def describe(report):
    """Który Twój test się wywrócił, w której linii i dlaczego."""
    name = report.nodeid.split("::", 1)[1] if "::" in report.nodeid else "import pliku z testami"
    crash = getattr(report.longrepr, "reprcrash", None)
    if crash:
        reason = crash.message
    else:  # plik nie dał się zaimportować — ostatnia linia „E   …” raportu, bez ścieżki
        reason = (str(report.longrepr).strip().splitlines() or ["?"])[-1].removeprefix("E").strip()
        reason = re.sub(r" \(\S+\.py\)$", "", reason)
    reason = reason.replace("DID NOT RAISE", "nie zgłoszono wyjątku")
    entries = getattr(getattr(report.longrepr, "reprtraceback", None), "reprentries", [])
    lines = [
        entry.reprfileloc.lineno
        for entry in entries
        if getattr(entry, "reprfileloc", None) and entry.reprfileloc.path.endswith("test_student.py")
    ]
    where = f"solution.py:{lines[-1]}: in {name}" if lines else name
    return f"{where}\n{textwrap.indent(reason, '    ')}"


def test_imports_target_module(monkeypatch):
    target = load(CORRECT)
    monkeypatch.setitem(sys.modules, "target", target)
    try:
        from solution import target as imported
    except ImportError:
        pytest.fail(
            "Zaimportuj cały moduł: import target — monkeypatch.setattr(target, ...) potrzebuje modułu.",
            pytrace=False,
        )
    if imported is not target:
        pytest.fail("Nazwa target w Twoim pliku musi wskazywać moduł target (import target).", pytrace=False)


def test_enough_tests(pytester):
    passed, _ = run_student_tests(pytester, CORRECT)
    if len(passed) < MIN_TESTS:
        pytest.fail(
            f"Napisz co najmniej {MIN_TESTS} testów przechodzących na poprawnej implementacji "
            f"(teraz: {len(passed)}).",
            pytrace=False,
        )


def test_passes_on_correct_implementation(pytester):
    _, failed = run_student_tests(pytester, CORRECT)
    if failed:
        more = f"\n\n…i {len(failed) - 3} więcej" if len(failed) > 3 else ""
        pytest.fail(
            "Twoje testy oblewają POPRAWNĄ implementację — sprawdź wartości oczekiwane i to, czy "
            "podmieniasz today i send_sms:\n\n"
            + "\n\n".join(describe(report) for report in failed[:3])
            + more,
            pytrace=False,
        )


@pytest.mark.parametrize("bug", BUGS)
def test_catches_bug(pytester, bug):
    _, failed = run_student_tests(pytester, BUGS[bug])
    if not failed:
        pytest.fail(
            f"Żaden Twój test nie oblał zepsutej implementacji: {bug}. "
            "Dopisz przypadek, na którym ten błąd daje zły wynik albo złe wywołania send_sms.",
            pytrace=False,
        )


def test_reference_implementation_follows_spec(monkeypatch):
    import datetime
    from unittest.mock import Mock

    target = load(CORRECT)
    with pytest.raises(ConnectionError):
        target.send_sms("+48 600 100 200", "test")
    monkeypatch.setattr(target, "today", lambda: datetime.date(2026, 3, 9))
    sms = Mock(side_effect=[ConnectionError("bramka nie odpowiada"), None])
    monkeypatch.setattr(target, "send_sms", sms)
    due = datetime.date(2026, 3, 10)
    invoices = [
        {"number": "FV/1", "phone": "+48 111", "due": due, "paid": False},
        {"number": "FV/2", "phone": "+48 222", "due": due, "paid": True},
        {"number": "FV/3", "phone": "+48 333", "due": due, "paid": False},
    ]
    assert target.remind_unpaid(invoices) == ["FV/3"]
    sms.assert_called_with("+48 333", "Jutro mija termin płatności faktury FV/3.")
