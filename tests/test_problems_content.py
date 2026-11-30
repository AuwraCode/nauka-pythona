"""Walidacja problemów z zakładki „Problemy” — część `make check`.

Ten sam kontrakt co lekcje (wzorzec przechodzi testy, starter je oblewa), plus meta.toml:
poziom trudności, tematy ze wspólnego słownika i moduł kursu, po którym problem jest do zrobienia.
"""

from pathlib import Path

import pytest

from app.content_rules import MAX_CODE_LINE, assertion_issues, gendered_forms, long_code_lines
from app.course import (
    FOLDER_RE,
    PROBLEM_FILE,
    PROBLEM_META,
    PROBLEM_TAGS,
    read_problem_meta,
    read_title,
    scan_course,
    split_hints,
)
from app.runner import run_tests

ROOT = Path(__file__).resolve().parent.parent
PROBLEMS = ROOT / "problems"
REQUIRED_FILES = (PROBLEM_FILE, PROBLEM_META, "starter.py", "test_solution.py", "hints.md", "solution.py")
MODULE_SLUGS = {module.slug for module in scan_course(ROOT / "course")}

PROBLEM_DIRS = sorted(p for p in PROBLEMS.iterdir() if p.is_dir()) if PROBLEMS.is_dir() else []


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_problem_numbers_and_slugs_are_unique():
    matches = [FOLDER_RE.match(p.name) for p in PROBLEM_DIRS]
    assert all(matches), f"nazwy folderów muszą mieć postać NN-slug: {[p.name for p in PROBLEM_DIRS]}"
    numbers = [m.group(1) for m in matches]
    slugs = [m.group(2) for m in matches]
    assert len(numbers) == len(set(numbers)), f"powtórzone numery: {numbers}"
    assert len(slugs) == len(set(slugs)), f"powtórzone slugi: {slugs}"


@pytest.mark.parametrize("problem_dir", PROBLEM_DIRS, ids=lambda p: p.name)
def test_problem_structure(problem_dir):
    missing = [name for name in REQUIRED_FILES if not (problem_dir / name).is_file()]
    assert not missing, f"Brakujące pliki: {missing}"
    statement = read(problem_dir / PROBLEM_FILE)
    assert read_title(problem_dir / PROBLEM_FILE), f"{PROBLEM_FILE} musi zaczynać się od '# Tytuł'"
    for heading in ("## Przykłady", "## Ograniczenia"):
        assert heading in statement, f"{PROBLEM_FILE} musi mieć sekcję '{heading}'"
    hints = split_hints(read(problem_dir / "hints.md"))
    assert 2 <= len(hints) <= 3, f"hints.md: oczekiwano 2–3 podpowiedzi, jest {len(hints)}"
    tests = read(problem_dir / "test_solution.py")
    assert "from solution import" in tests, "testy muszą importować kod z modułu solution"
    assert not assertion_issues(tests), assertion_issues(tests)


@pytest.mark.parametrize("problem_dir", PROBLEM_DIRS, ids=lambda p: p.name)
def test_problem_meta(problem_dir):
    meta = read_problem_meta(problem_dir / PROBLEM_META)  # zgłasza ValueError z opisem błędu
    assert 1 <= len(meta["tags"]) <= 3, "1–3 tematy w tags"
    unknown = [tag for tag in meta["tags"] if tag not in PROBLEM_TAGS]
    assert not unknown, f"nieznane tematy {unknown} — użyj tych z PROBLEM_TAGS w app/course.py"
    assert meta["requires"] in MODULE_SLUGS, f"requires = slug modułu kursu, jeden z {sorted(MODULE_SLUGS)}"


@pytest.mark.parametrize("problem_dir", PROBLEM_DIRS, ids=lambda p: p.name)
def test_problem_text_rules(problem_dir):
    for name in (PROBLEM_FILE, "hints.md", "starter.py", "solution.py"):
        forms = gendered_forms(read(problem_dir / name))
        assert not forms, f"{name}: formy rodzajowe {forms} — zwracaj się do ucznia bez rodzaju"
    for name in (PROBLEM_FILE, "hints.md"):
        long = long_code_lines(read(problem_dir / name))
        assert not long, f"{name}: linie kodu dłuższe niż {MAX_CODE_LINE} znaki: {long}"


@pytest.mark.parametrize("problem_dir", PROBLEM_DIRS, ids=lambda p: p.name)
def test_problem_reference_solution_passes(problem_dir):
    result = run_tests(read(problem_dir / "solution.py"), problem_dir / "test_solution.py")
    assert result.status == "passed", f"{result.summary}\n{result.output}"
    assert result.total >= 6, f"za mało testów: {result.total}"


@pytest.mark.parametrize("problem_dir", PROBLEM_DIRS, ids=lambda p: p.name)
def test_problem_starter_fails_on_assertions(problem_dir):
    result = run_tests(read(problem_dir / "starter.py"), problem_dir / "test_solution.py")
    assert result.status == "failed", f"Starter: {result.summary}\n{result.output}"
