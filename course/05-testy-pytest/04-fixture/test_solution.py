"""Sprawdzarka lekcji „Fixture'y”.

Plik ucznia (solution.py) uruchamiamy pytesterem jako test_student.py obok modułu target:
z poprawną implementacją testy mają przejść, a każdą zepsutą musi oblać co najmniej jeden test.
Dodatkowo sprawdzamy, że testy korzystają z własnego fixture'a i z tmp_path.
"""

import re
import sys
import textwrap
import types
from pathlib import Path

import pytest

CORRECT = '''\
from pathlib import Path


class TodoList:
    def __init__(self, path):
        self.path = Path(path)
        self.tasks = {}  # tytuł -> czy zrobione; słownik pamięta kolejność dodawania
        if self.path.exists():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    self.tasks[line[4:]] = line.startswith("[x]")

    def add(self, title):
        title = title.strip()
        if not title:
            raise ValueError("tytuł zadania nie może być pusty")
        if title in self.tasks:
            raise ValueError(f"zadanie {title!r} już jest na liście")
        self.tasks[title] = False

    def complete(self, title):
        if title not in self.tasks:
            raise ValueError(f"nie ma zadania {title!r}")
        self.tasks[title] = True

    def pending(self):
        return [title for title, done in self.tasks.items() if not done]

    def save(self):
        lines = [f"[{'x' if done else ' '}] {title}\\n" for title, done in self.tasks.items()]
        self.path.write_text("".join(lines), encoding="utf-8")
'''


def mutant(*changes):
    """Poprawna implementacja z celowymi zmianami: mutant(stary, nowy, stary2, nowy2, ...)."""
    source = CORRECT
    for old, new in zip(changes[::2], changes[1::2], strict=True):
        assert old in source, f"nie ma takiego fragmentu: {old!r}"
        source = source.replace(old, new)
    return source


LINE_FORMAT = "f\"[{'x' if done else ' '}] {title}\\n\""
STRIP_AND_CHECK = '''\
        title = title.strip()
        if not title:
            raise ValueError("tytuł zadania nie może być pusty")
'''

BUGS = {
    "pending() zwraca też zadania zrobione": mutant(
        "[title for title, done in self.tasks.items() if not done]", "list(self.tasks)"
    ),
    "complete() z nieznanym tytułem nic nie robi": mutant(
        "        if title not in self.tasks:\n"
        '            raise ValueError(f"nie ma zadania {title!r}")\n'
        "        self.tasks[title] = True\n",
        "        if title in self.tasks:\n            self.tasks[title] = True\n",
    ),
    "przyjmuje tytuł z samych spacji": mutant(
        STRIP_AND_CHECK,
        '        if not title:\n            raise ValueError("tytuł zadania nie może być pusty")\n'
        "        title = title.strip()\n",
    ),
    "save() zapisuje wszystkie zadania jako niezrobione": mutant(LINE_FORMAT, 'f"[ ] {title}\\n"'),
    "wczytuje tytuły razem ze znakiem końca linii": mutant("splitlines()", "splitlines(keepends=True)"),
    "zapisuje plik w innym formacie niż opisany": mutant(
        LINE_FORMAT,
        'f"{title};{int(done)}\\n"',
        'self.tasks[line[4:]] = line.startswith("[x]")',
        'self.tasks[line.rsplit(";", 1)[0]] = line.endswith(";1")',
    ),
    "wszystkie listy dzielą jeden słownik zadań": mutant(
        "    def __init__(self, path):\n",
        "    def __init__(self, path, tasks={}):\n",
        "        self.tasks = {}  # tytuł",
        "        self.tasks = tasks  # tytuł",
    ),
}

MIN_TESTS = 7
STUDENT = Path("solution.py").read_text(encoding="utf-8")  # Twój plik z testami


def load(source):
    """Wykonuje kod implementacji i zwraca go jako moduł target."""
    module = types.ModuleType("target")
    exec(source, module.__dict__)
    return module


def student_run(pytester, implementation):
    """Uruchamia Twoje testy na podanej implementacji modułu target (wynik: HookRecorder)."""
    (pytester.path / "target.py").write_text(implementation, encoding="utf-8")
    (pytester.path / "test_student.py").write_text(STUDENT, encoding="utf-8")
    return pytester.inline_run("-p", "no:cacheprovider", "-q")


def run_student_tests(pytester, implementation):
    passed, _, failed = student_run(pytester, implementation).listoutcomes()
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
        from solution import TodoList
    except ImportError:
        pytest.fail("Zaimportuj testowaną klasę: from target import TodoList", pytrace=False)
    if TodoList is not target.TodoList:
        pytest.fail("Testuj TodoList z modułu target — nie definiuj własnej w pliku z testami.", pytrace=False)


def test_enough_tests(pytester):
    passed, _ = run_student_tests(pytester, CORRECT)
    if len(passed) < MIN_TESTS:
        pytest.fail(
            f"Napisz co najmniej {MIN_TESTS} testów przechodzących na poprawnej implementacji "
            f"(teraz: {len(passed)}).",
            pytrace=False,
        )


def test_uses_own_fixture_and_tmp_path(pytester):
    recorder = student_run(pytester, CORRECT)
    used = [call.fixturedef for call in recorder.getcalls("pytest_fixture_setup")]
    # fixture'y z Twojego pliku mają baseid = ścieżka pliku; wbudowane (tmp_path, capsys…) — pusty
    if not any(fixture.baseid for fixture in used):
        pytest.fail(
            "Zdefiniuj co najmniej jeden własny fixture (@pytest.fixture) i poproś o niego w teście.",
            pytrace=False,
        )
    if not any(fixture.argname in ("tmp_path", "tmp_path_factory") for fixture in used):
        pytest.fail("Pliki w testach twórz w katalogu tymczasowym — użyj fixture'a tmp_path.", pytrace=False)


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


def test_reference_implementation_follows_spec(tmp_path):
    TodoList = load(CORRECT).TodoList
    path = tmp_path / "todo.txt"
    todo = TodoList(path)
    todo.add(" Kupić mleko ")
    todo.add("Wynieść śmieci")
    todo.complete("Kupić mleko")
    todo.save()
    assert path.read_text(encoding="utf-8") == "[x] Kupić mleko\n[ ] Wynieść śmieci\n"
    assert TodoList(path).pending() == ["Wynieść śmieci"]
    with pytest.raises(ValueError):
        todo.add("   ")
    with pytest.raises(ValueError):
        todo.complete("Nie ma takiego")
