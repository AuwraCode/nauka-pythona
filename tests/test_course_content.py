"""Walidacja treści kursu — `make check` (wchodzi też w `make test`).

Dla każdej lekcji sprawdza strukturę plików i to, że rozwiązanie wzorcowe przechodzi
testy, a kod startowy je oblewa — tym samym runnerem, którego używa aplikacja.
"""

from pathlib import Path

import pytest

from app.course import FOLDER_RE, LIVECODING_MODULE, PUBLIC_MARKER, parse_folder_name, read_title, split_hints
from app.runner import run_tests

COURSE = Path(__file__).resolve().parent.parent / "course"
REQUIRED_FILES = ("lesson.md", "starter.py", "test_solution.py", "hints.md", "solution.py")

MODULE_DIRS = sorted(p for p in COURSE.iterdir() if p.is_dir())
LESSON_DIRS = sorted(lesson for module in MODULE_DIRS for lesson in module.iterdir() if lesson.is_dir())
LIVECODING_DIRS = [p for p in LESSON_DIRS if parse_folder_name(p.parent.name) == LIVECODING_MODULE]


def lesson_name(path: Path) -> str:
    return f"{path.parent.name}/{path.name}"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_module_slugs_are_unique():
    slugs = [parse_folder_name(module.name) for module in MODULE_DIRS]
    assert len(slugs) == len(set(slugs)), f"Powtórzone slugi modułów: {slugs}"


@pytest.mark.parametrize("module_dir", MODULE_DIRS, ids=lambda p: p.name)
def test_module(module_dir):
    assert FOLDER_RE.match(module_dir.name), f"{module_dir.name!r}: nazwa musi mieć postać NN-slug (ASCII)"
    assert read_title(module_dir / "README.md"), "README.md musi zaczynać się od '# Tytuł'"
    slugs = [parse_folder_name(p.name) for p in module_dir.iterdir() if p.is_dir()]
    assert len(slugs) == len(set(slugs)), f"Powtórzone slugi lekcji: {slugs}"


@pytest.mark.parametrize("lesson_dir", LESSON_DIRS, ids=lesson_name)
def test_lesson_structure(lesson_dir):
    assert FOLDER_RE.match(lesson_dir.name), f"{lesson_dir.name!r}: nazwa musi mieć postać NN-slug (ASCII)"
    missing = [name for name in REQUIRED_FILES if not (lesson_dir / name).is_file()]
    assert not missing, f"Brakujące pliki: {missing}"
    assert read_title(lesson_dir / "lesson.md"), "lesson.md musi zaczynać się od '# Tytuł'"
    assert "## Zadanie" in read(lesson_dir / "lesson.md"), "lesson.md musi mieć sekcję '## Zadanie'"
    if lesson_dir not in LIVECODING_DIRS:  # w Livecodingu treść zadania nie może podpowiadać
        assert "## Typowe błędy" in read(lesson_dir / "lesson.md"), "lesson.md musi mieć sekcję '## Typowe błędy'"
    hints = split_hints(read(lesson_dir / "hints.md"))
    assert 2 <= len(hints) <= 3, f"hints.md: oczekiwano 2–3 podpowiedzi, jest {len(hints)}"
    tests = read(lesson_dir / "test_solution.py")
    assert "from solution import" in tests, "testy muszą importować kod z modułu solution"
    assert "pytest.raises" in tests, "testy muszą sprawdzać też złe dane (pytest.raises)"


@pytest.mark.parametrize("lesson_dir", LESSON_DIRS, ids=lesson_name)
def test_reference_solution_passes(lesson_dir):
    result = run_tests(read(lesson_dir / "solution.py"), lesson_dir / "test_solution.py")
    assert result.status == "passed", f"{result.summary}\n{result.output}"
    assert result.total >= 4, f"za mało testów: {result.total}"


@pytest.mark.parametrize("lesson_dir", LESSON_DIRS, ids=lesson_name)
def test_starter_fails_on_assertions(lesson_dir):
    result = run_tests(read(lesson_dir / "starter.py"), lesson_dir / "test_solution.py")
    # „failed”, a nie „error”: starter ma się importować i oblewać testy na asercjach.
    assert result.status == "failed", f"Starter: {result.summary}\n{result.output}"


@pytest.mark.parametrize("lesson_dir", LIVECODING_DIRS, ids=lesson_name)
def test_livecoding_task_has_public_and_hidden_tests(lesson_dir):
    tests = lesson_dir / "test_solution.py"
    assert f"pytest.mark.{PUBLIC_MARKER}" in read(tests), "zadanie do Livecodingu potrzebuje testów @pytest.mark.public"
    solution, starter = read(lesson_dir / "solution.py"), read(lesson_dir / "starter.py")
    public = run_tests(solution, tests, marker=PUBLIC_MARKER)
    assert public.status == "passed", f"{public.summary}\n{public.output}"
    assert public.total >= 2, "potrzeba co najmniej 2 jawnych testów przykładowych"
    assert public.total < run_tests(solution, tests).total, "część testów musi zostać ukryta do zatwierdzenia"
    assert run_tests(starter, tests, marker=PUBLIC_MARKER).status == "failed", "starter ma oblewać testy jawne"
