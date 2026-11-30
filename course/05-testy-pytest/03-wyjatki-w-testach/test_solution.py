"""Sprawdzarka lekcji „Wyjątki w testach”.

Plik ucznia (solution.py) uruchamiamy pytesterem jako test_student.py obok modułu target:
z poprawną implementacją testy mają przejść, a każdą zepsutą musi oblać co najmniej jeden test.
"""

import re
import sys
import textwrap
import types
from pathlib import Path

import pytest

CORRECT = '''\
import re

TIME_FORMAT = re.compile(r"([0-9]{1,2}):([0-9]{2})")


def parse_time(text):
    if not isinstance(text, str):
        raise TypeError(f"czas musi być napisem, a jest typu {type(text).__name__}")
    match = TIME_FORMAT.fullmatch(text.strip())
    if match is None:
        raise ValueError(f"zły format czasu: {text!r} (oczekiwano GG:MM)")
    hours, minutes = int(match.group(1)), int(match.group(2))
    if hours > 23:
        raise ValueError(f"godzina poza zakresem 0–23: {hours}")
    if minutes > 59:
        raise ValueError(f"minuty poza zakresem 0–59: {minutes}")
    return hours * 60 + minutes
'''


def mutant(*changes):
    """Poprawna implementacja z celowymi zmianami: mutant(stary, nowy, stary2, nowy2, ...)."""
    source = CORRECT
    for old, new in zip(changes[::2], changes[1::2], strict=True):
        assert old in source, f"nie ma takiego fragmentu: {old!r}"
        source = source.replace(old, new)
    return source


FORMAT_CHECK = '''\
    match = TIME_FORMAT.fullmatch(text.strip())
    if match is None:
        raise ValueError(f"zły format czasu: {text!r} (oczekiwano GG:MM)")
    hours, minutes = int(match.group(1)), int(match.group(2))
'''
RANGE_CHECKS = '''\
    if hours > 23:
        raise ValueError(f"godzina poza zakresem 0–23: {hours}")
    if minutes > 59:
        raise ValueError(f"minuty poza zakresem 0–59: {minutes}")
'''

BUGS = {
    "liczy godziny razy 100 zamiast razy 60": mutant("hours * 60 + minutes", "hours * 100 + minutes"),
    "nie ignoruje spacji na brzegach": mutant("TIME_FORMAT.fullmatch(text.strip())", "TIME_FORMAT.fullmatch(text)"),
    "przepuszcza godzinę 24": mutant("if hours > 23:", "if hours > 24:"),
    "przepuszcza 60 minut": mutant("if minutes > 59:", "if minutes > 60:"),
    "nie sprawdza formatu — zły napis kończy się przypadkowym błędem": mutant(
        FORMAT_CHECK,
        '    hours_text, minutes_text = text.strip().split(":")\n'
        "    hours, minutes = int(hours_text), int(minutes_text)\n",
    ),
    "błąd minut zgłasza z komunikatem o godzinie": mutant(
        RANGE_CHECKS,
        "    if hours > 23 or minutes > 59:\n"
        '        raise ValueError(f"godzina poza zakresem: {text!r}")\n',
    ),
    "nie sprawdza typu — dla None zgłasza AttributeError": mutant(
        '    if not isinstance(text, str):\n'
        '        raise TypeError(f"czas musi być napisem, a jest typu {type(text).__name__}")\n',
        "",
    ),
}

MIN_TESTS = 6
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
        from solution import parse_time
    except ImportError:
        pytest.fail("Zaimportuj testowaną funkcję: from target import parse_time", pytrace=False)
    if parse_time is not target.parse_time:
        pytest.fail("Testuj parse_time z modułu target — nie definiuj własnej w pliku z testami.", pytrace=False)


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
            "Dopisz przypadek, na którym ten błąd daje zły wynik albo zły wyjątek.",
            pytrace=False,
        )


def test_reference_implementation_follows_spec():
    parse_time = load(CORRECT).parse_time
    assert parse_time("7:05") == 425
    assert parse_time(" 23:59 ") == 1439
    with pytest.raises(TypeError, match="napisem"):
        parse_time(None)
    with pytest.raises(ValueError, match="format"):
        parse_time("12-30")
    with pytest.raises(ValueError, match="godzina"):
        parse_time("24:00")
    with pytest.raises(ValueError, match="minuty"):
        parse_time("12:60")
