"""Sprawdzarka lekcji „Przypadki brzegowe”.

Plik ucznia (solution.py) uruchamiamy pytesterem jako test_student.py obok modułu target:
z poprawną implementacją testy mają przejść, a każdą zepsutą musi oblać co najmniej jeden test.
Każda zepsuta wersja działa dobrze dla typowych danych i myli się tylko na jednym przypadku brzegowym.
"""

import re
import sys
import textwrap
import types
from pathlib import Path

import pytest

CORRECT = '''\
import re


def format_thousands(n):
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"n musi być liczbą całkowitą, a jest typu {type(n).__name__}")
    return f"{n:,}".replace(",", " ")


def initials(full_name):
    if not isinstance(full_name, str):
        raise TypeError(f"full_name musi być napisem, a jest typu {type(full_name).__name__}")
    words = re.findall(r"[^\\s-]+", full_name)
    return "".join(word[0].upper() for word in words)
'''


def mutant(*changes):
    """Poprawna implementacja z celowymi zmianami: mutant(stary, nowy, stary2, nowy2, ...)."""
    source = CORRECT
    for old, new in zip(changes[::2], changes[1::2], strict=True):
        assert old in source, f"nie ma takiego fragmentu: {old!r}"
        source = source.replace(old, new)
    return source


FORMAT = '    return f"{n:,}".replace(",", " ")\n'
FIND_WORDS = 're.findall(r"[^\\s-]+", full_name)'

BUGS = {
    # --- format_thousands: inne, „ręczne” implementacje, każda z jedną luką ---
    "format_thousands: zero zamienia na pusty napis": mutant(
        FORMAT,
        '''\
    sign = "-" if n < 0 else ""
    n = abs(n)
    groups = []
    while n > 0:
        groups.append(f"{n % 1000:03d}")
        n //= 1000
    return sign + " ".join(reversed(groups)).lstrip("0")
''',
    ),
    "format_thousands: gubi zera na początku grup": mutant(
        FORMAT,
        '''\
    sign = "-" if n < 0 else ""
    n = abs(n)
    groups = []
    while n >= 1000:
        groups.append(str(n % 1000))
        n //= 1000
    groups.append(str(n))
    return sign + " ".join(reversed(groups))
''',
    ),
    "format_thousands: grupuje minus razem z cyframi": mutant(
        FORMAT,
        '''\
    digits = str(n)
    groups = []
    while digits:
        groups.append(digits[-3:])
        digits = digits[:-3]
    return " ".join(reversed(groups))
''',
    ),
    "format_thousands: liczby do 1000 włącznie zostawia bez spacji": mutant(
        FORMAT, "    if abs(n) <= 1000:\n        return str(n)\n" + FORMAT
    ),
    "format_thousands: liczy na floatach i psuje ogromne liczby": mutant('f"{n:,}"', 'f"{n:,.0f}"'),
    "format_thousands: przyjmuje True i False jak liczby": mutant(
        "if isinstance(n, bool) or not isinstance(n, int):", "if not isinstance(n, int):"
    ),
    # --- initials ---
    "initials: wywraca się na kilku spacjach pod rząd": mutant(
        FIND_WORDS, 'full_name.replace("-", " ").split(" ")'
    ),
    "initials: nie dzieli słów na łącznikach": mutant(FIND_WORDS, "full_name.split()"),
    "initials: nie zamienia liter na wielkie": mutant("word[0].upper()", "word[0]"),
    "initials: usuwa polskie litery przed wzięciem inicjałów": mutant(
        FIND_WORDS, 're.findall(r"[^\\s-]+", full_name.encode("ascii", "ignore").decode("ascii"))'
    ),
}

MIN_TESTS = 12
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
        from solution import format_thousands, initials
    except ImportError:
        pytest.fail("Zaimportuj testowane funkcje: from target import format_thousands, initials", pytrace=False)
    if format_thousands is not target.format_thousands or initials is not target.initials:
        pytest.fail("Testuj funkcje z modułu target — nie definiuj własnych w pliku z testami.", pytrace=False)


def test_enough_tests(pytester):
    passed, _ = run_student_tests(pytester, CORRECT)
    if len(passed) < MIN_TESTS:
        pytest.fail(
            f"Napisz co najmniej {MIN_TESTS} przypadków testowych przechodzących na poprawnej "
            f"implementacji (teraz: {len(passed)}). Każdy wiersz parametrize to osobny przypadek.",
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
            f"Żaden Twój test nie oblał zepsutej implementacji — {bug}. "
            "Ta wersja działa dla typowych danych; znajdź przypadek brzegowy, na którym się myli.",
            pytrace=False,
        )


def test_reference_implementation_follows_spec():
    target = load(CORRECT)
    assert target.format_thousands(-1234567) == "-1 234 567"
    assert target.format_thousands(10**18 + 1) == "1 000 000 000 000 000 001"
    assert target.initials("  maria   Skłodowska-Curie ") == "MSC"
    assert target.initials("") == ""
    with pytest.raises(TypeError):
        target.format_thousands(True)
    with pytest.raises(TypeError):
        target.initials(None)
