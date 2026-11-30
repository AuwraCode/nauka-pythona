"""Sprawdzarka lekcji „Parametryzacja testów”.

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
import unicodedata


def slugify(text, separator="-"):
    if not isinstance(text, str):
        raise TypeError(f"text musi być napisem, a jest typu {type(text).__name__}")
    text = text.replace("ł", "l").replace("Ł", "L")  # NFKD nie rozkłada litery ł
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    words = re.findall(r"[a-z0-9]+", text.lower())
    return separator.join(words)
'''


def mutant(*changes):
    """Poprawna implementacja z celowymi zmianami: mutant(stary, nowy, stary2, nowy2, ...)."""
    source = CORRECT
    for old, new in zip(changes[::2], changes[1::2], strict=True):
        assert old in source, f"nie ma takiego fragmentu: {old!r}"
        source = source.replace(old, new)
    return source


FIND_AND_JOIN = 'words = re.findall(r"[a-z0-9]+", text.lower())\n    return separator.join(words)'

BUGS = {
    "nie zamienia wielkich liter na małe": mutant(
        're.findall(r"[a-z0-9]+", text.lower())', 're.findall(r"[a-zA-Z0-9]+", text)'
    ),
    "usuwa polskie litery zamiast je zamieniać": mutant(
        '    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")\n', ""
    ),
    "gubi literę ł": mutant('    text = text.replace("ł", "l").replace("Ł", "L")  # NFKD nie rozkłada litery ł\n', ""),
    "usuwa cyfry": mutant('r"[a-z0-9]+"', 'r"[a-z]+"'),
    "każdy znak spoza liter i cyfr zamienia na osobny separator": mutant(
        FIND_AND_JOIN, 'return re.sub(r"[^a-z0-9]", separator, text.lower()).strip(separator)'
    ),
    "zostawia separator na początku i na końcu": mutant(
        FIND_AND_JOIN, 'return re.sub(r"[^a-z0-9]+", separator, text.lower())'
    ),
    "ignoruje argument separator": mutant("return separator.join(words)", 'return "-".join(words)'),
}

MIN_CASES = 8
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
        from solution import slugify
    except ImportError:
        pytest.fail("Zaimportuj testowaną funkcję: from target import slugify", pytrace=False)
    if slugify is not target.slugify:
        pytest.fail("Testuj slugify z modułu target — nie definiuj własnej w pliku z testami.", pytrace=False)


def test_enough_cases(pytester):
    passed, _ = run_student_tests(pytester, CORRECT)
    if len(passed) < MIN_CASES:
        pytest.fail(
            f"Napisz co najmniej {MIN_CASES} przypadków testowych przechodzących na poprawnej "
            f"implementacji (teraz: {len(passed)}). Każdy wiersz parametrize to osobny przypadek.",
            pytrace=False,
        )


def test_uses_parametrize(pytester):
    passed, _ = run_student_tests(pytester, CORRECT)
    if not any("[" in report.nodeid for report in passed):
        pytest.fail(
            "Żaden Twój przechodzący test nie jest sparametryzowany — użyj @pytest.mark.parametrize.",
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
    slugify = load(CORRECT).slugify
    assert slugify("Zażółć gęślą jaźń") == "zazolc-gesla-jazn"
    assert slugify("  Python 3.14 — nowości! ", "_") == "python_3_14_nowosci"
    assert slugify("?!") == ""
    with pytest.raises(TypeError, match="napisem"):
        slugify(None)
