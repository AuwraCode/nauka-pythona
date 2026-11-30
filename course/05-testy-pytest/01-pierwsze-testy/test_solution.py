"""Sprawdzarka lekcji „Pierwsze testy”.

W module 05 to uczeń pisze testy. Jego plik (solution.py) uruchamiamy pytesterem jako
test_student.py obok modułu target: raz z poprawną implementacją (testy mają przejść),
a potem z każdą zepsutą — każdą musi oblać co najmniej jeden test.
"""

import re
import sys
import textwrap
import types
from pathlib import Path

import pytest

CORRECT = '''\
def is_leap_year(year):
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def days_in_month(year, month):
    if not 1 <= month <= 12:
        raise ValueError(f"miesiąc musi być z zakresu 1–12, a jest {month}")
    if month == 2:
        return 29 if is_leap_year(year) else 28
    if month in (4, 6, 9, 11):
        return 30
    return 31
'''


def mutant(*changes):
    """Poprawna implementacja z celowymi zmianami: mutant(stary, nowy, stary2, nowy2, ...)."""
    source = CORRECT
    for old, new in zip(changes[::2], changes[1::2], strict=True):
        assert old in source, f"nie ma takiego fragmentu: {old!r}"
        source = source.replace(old, new)
    return source


LEAP_RULE = "year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)"

BUGS = {
    "każdy rok podzielny przez 4 uznaje za przestępny": mutant(LEAP_RULE, "year % 4 == 0"),
    "lata podzielne przez 400 uznaje za zwykłe": mutant(LEAP_RULE, "year % 4 == 0 and year % 100 != 0"),
    "luty ma zawsze 28 dni": mutant("return 29 if is_leap_year(year) else 28", "return 28"),
    "długość lutego liczy uproszczoną regułą year % 4": mutant(
        "29 if is_leap_year(year) else 28", "29 if year % 4 == 0 else 28"
    ),
    "uznaje, że 30 dni mają wszystkie parzyste miesiące": mutant("month in (4, 6, 9, 11)", "month % 2 == 0"),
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


def test_imports_from_target(monkeypatch):
    target = load(CORRECT)
    monkeypatch.setitem(sys.modules, "target", target)
    try:
        from solution import days_in_month, is_leap_year
    except ImportError:
        pytest.fail("Zaimportuj testowane funkcje: from target import days_in_month, is_leap_year", pytrace=False)
    if is_leap_year is not target.is_leap_year or days_in_month is not target.days_in_month:
        pytest.fail("Testuj funkcje z modułu target — nie definiuj własnych w pliku z testami.", pytrace=False)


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
            "Twoje testy oblewają POPRAWNĄ implementację — sprawdź wartości oczekiwane:\n\n"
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
            "Dopisz przypadek, na którym ten błąd daje zły wynik.",
            pytrace=False,
        )


def test_reference_implementation_follows_spec():
    target = load(CORRECT)
    assert target.is_leap_year(2024) is True
    assert target.is_leap_year(1900) is False
    assert target.days_in_month(2000, 2) == 29
    with pytest.raises(ValueError, match="1–12"):
        target.days_in_month(2026, 13)
