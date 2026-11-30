"""Sprawdzarka lekcji „TDD: najpierw test, potem kod”.

Uczeń pisze w jednym pliku implementację sum_numbers i testy. Sprawdzamy dwie rzeczy:
1. Implementację — zwykłymi testami ukrytymi (from solution import sum_numbers).
2. Testy ucznia — pytesterem: plik ucznia (test_student.py) uruchamiamy bez zmian (testy mają
   przechodzić na jego kodzie), z dopisaną na końcu poprawną implementacją (mają przejść)
   i z dopisaną każdą zepsutą (każdą musi oblać co najmniej jeden test). Definicja dopisana
   na końcu modułu nadpisuje definicję ucznia, a testy szukają sum_numbers w chwili wywołania.
"""

import re
import textwrap
from pathlib import Path

import pytest

from solution import sum_numbers  # Twoja implementacja

CORRECT = '''\
import re


def sum_numbers(text):
    if not isinstance(text, str):
        raise TypeError(f"text musi być napisem, a jest typu {type(text).__name__}")
    if not text.strip():
        return 0
    numbers = [int(part) for part in re.split(r"[,\\n]", text)]
    negatives = [number for number in numbers if number < 0]
    if negatives:
        raise ValueError("liczby ujemne są niedozwolone: " + ", ".join(str(n) for n in negatives))
    return sum(number for number in numbers if number <= 1000)
'''


def mutant(*changes):
    """Poprawna implementacja z celowymi zmianami: mutant(stary, nowy, stary2, nowy2, ...)."""
    source = CORRECT
    for old, new in zip(changes[::2], changes[1::2], strict=True):
        assert old in source, f"nie ma takiego fragmentu: {old!r}"
        source = source.replace(old, new)
    return source


SPLIT = 're.split(r"[,\\n]", text)'

BUGS = {
    "pusty napis kończy się błędem": mutant("    if not text.strip():\n        return 0\n", ""),
    "nowa linia nie rozdziela liczb": mutant(SPLIT, 'text.split(",")'),
    "sumuje tylko dwie pierwsze liczby": mutant(f"for part in {SPLIT}]", f"for part in {SPLIT}][:2]"),
    "w komunikacie podaje tylko pierwszą liczbę ujemną": mutant(
        '", ".join(str(n) for n in negatives)', "str(negatives[0])"
    ),
    "pomija też liczbę 1000": mutant("if number <= 1000", "if number < 1000"),
    "nie pomija liczb większych niż 1000": mutant(
        "sum(number for number in numbers if number <= 1000)", "sum(numbers)"
    ),
    "nie sprawdza typu — dla liczby zgłasza AttributeError": mutant(
        "    if not isinstance(text, str):\n"
        '        raise TypeError(f"text musi być napisem, a jest typu {type(text).__name__}")\n',
        "",
    ),
}

MIN_TESTS = 6
STUDENT = Path("solution.py").read_text(encoding="utf-8")  # Twój plik: implementacja + testy
OVERRIDE = "\n\n\n# --- sprawdzarka: na czas tego uruchomienia sum_numbers zostaje podmieniona ---\n"


def run_student_tests(pytester, implementation=None):
    """Uruchamia Twoje testy na Twojej implementacji albo (gdy podana) na podmienionej."""
    source = STUDENT if implementation is None else STUDENT + OVERRIDE + implementation
    (pytester.path / "test_student.py").write_text(source, encoding="utf-8")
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


def failures_message(title, failed):
    more = f"\n\n…i {len(failed) - 3} więcej" if len(failed) > 3 else ""
    return title + "\n\n" + "\n\n".join(describe(report) for report in failed[:3]) + more


# --- 1. Twoja implementacja (testy ukryte) ---


SUM_CASES = [
    ("", 0),
    ("   ", 0),
    ("7", 7),
    ("1,2", 3),
    ("1,2,3,4,5", 15),
    ("10\n20", 30),
    ("1\n2,3", 6),
    (" 4 , 5 ", 9),
    ("0,0", 0),
    ("2,1001", 2),
    ("1000,1", 1001),
    ("5000", 0),
]
NEGATIVE_CASES = [
    ("-3", "liczby ujemne są niedozwolone: -3"),
    ("-1,2,-5", "liczby ujemne są niedozwolone: -1, -5"),
    ("1\n-2,3,-4,-6", "liczby ujemne są niedozwolone: -2, -4, -6"),
]


# Nazwy przypadków z repr(), żeby "\n" nie łamało nazwy testu na dwie linie.
@pytest.mark.parametrize(("text", "expected"), SUM_CASES, ids=[repr(text) for text, _ in SUM_CASES])
def test_implementation_sums_numbers(text, expected):
    result = sum_numbers(text)
    assert result == expected, f"sum_numbers({text!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(("text", "message"), NEGATIVE_CASES, ids=[repr(text) for text, _ in NEGATIVE_CASES])
def test_implementation_rejects_negative_numbers(text, message):
    with pytest.raises(ValueError) as excinfo:
        sum_numbers(text)
    assert str(excinfo.value) == message, (
        f"komunikat dla sum_numbers({text!r}) powinien brzmieć {message!r}, a brzmi {str(excinfo.value)!r}"
    )


@pytest.mark.parametrize("text", ["1,,2", "a", "1,b"], ids=repr)
def test_implementation_rejects_text_that_is_not_a_number(text):
    with pytest.raises(ValueError):
        sum_numbers(text)


@pytest.mark.parametrize("text", [None, 12, ["1", "2"]], ids=repr)
def test_implementation_rejects_non_text(text):
    with pytest.raises(TypeError):
        sum_numbers(text)


# --- 2. Twoje testy (pytester) ---


def test_your_tests_pass_on_your_code(pytester):
    _, failed = run_student_tests(pytester)
    if failed:
        pytest.fail(
            failures_message("Twoje testy oblewają Twój kod — to faza czerwona: popraw implementację.", failed),
            pytrace=False,
        )


def test_enough_tests(pytester):
    passed, _ = run_student_tests(pytester, CORRECT)
    if len(passed) < MIN_TESTS:
        pytest.fail(
            f"Napisz co najmniej {MIN_TESTS} testów przechodzących na poprawnej implementacji "
            f"(teraz: {len(passed)}).",
            pytrace=False,
        )


def test_your_tests_pass_on_correct_implementation(pytester):
    _, failed = run_student_tests(pytester, CORRECT)
    if failed:
        pytest.fail(
            failures_message(
                "Twoje testy oblewają POPRAWNĄ implementację — sprawdzają coś innego niż opis zadania:",
                failed,
            ),
            pytrace=False,
        )


@pytest.mark.parametrize("bug", BUGS)
def test_your_tests_catch_bug(pytester, bug):
    _, failed = run_student_tests(pytester, BUGS[bug])
    if not failed:
        pytest.fail(
            f"Żaden Twój test nie oblał zepsutej implementacji: {bug}. "
            "Dopisz przypadek, na którym ten błąd daje zły wynik albo zły wyjątek.",
            pytrace=False,
        )
