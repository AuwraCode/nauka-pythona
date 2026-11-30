"""Walidacja treści kursu — `make check` (wchodzi też w `make test`).

Dla każdej lekcji sprawdza strukturę plików i to, że rozwiązanie wzorcowe przechodzi
testy, a kod startowy je oblewa — tym samym runnerem, którego używa aplikacja. Do tego
zasady z CLAUDE.md: zwroty bez form rodzajowych, 3–5 par ❌/✅ w „Typowych błędach”,
komunikaty asercji „… powinno zwrócić …” i przykłady kodu mieszczące się w kolumnie teorii.
"""

import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from app.content_rules import MAX_CODE_LINE, assertion_issues, gendered_forms, long_code_lines, mistake_pairs
from app.course import (
    FOLDER_RE,
    ICON_FILE,
    LIVECODING_MODULE,
    PUBLIC_MARKER,
    parse_folder_name,
    read_title,
    split_hints,
)
from app.runner import run_tests

COURSE = Path(__file__).resolve().parent.parent / "course"
REQUIRED_FILES = ("lesson.md", "starter.py", "test_solution.py", "hints.md", "solution.py")

MODULE_DIRS = sorted(p for p in COURSE.iterdir() if p.is_dir())
LESSON_DIRS = sorted(lesson for module in MODULE_DIRS for lesson in module.iterdir() if lesson.is_dir())
LIVECODING_DIRS = [p for p in LESSON_DIRS if parse_folder_name(p.parent.name) == LIVECODING_MODULE]
# Lekcje, w których uczeń pisze testy: sprawdzarka ma własne asercje (moduł 05, lekcja 08-07).
TEST_WRITING_DIRS = [p for p in LESSON_DIRS if p.parent.name.startswith("05-")] + [
    p for p in LESSON_DIRS if p.parent.name.startswith("08-") and p.name.startswith("07-")
]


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


SVG_NS = "{http://www.w3.org/2000/svg}"


@pytest.mark.parametrize("module_dir", MODULE_DIRS, ids=lambda p: p.name)
def test_module_icon(module_dir):
    icon = module_dir / ICON_FILE
    assert icon.is_file(), f"Brak {ICON_FILE} — każdy moduł ma ikonę (wzór: course/01-podstawy/{ICON_FILE})"
    assert icon.stat().st_size < 4096, f"{ICON_FILE} ma ponad 4 kB — ikona ma być prostym rysunkiem liniowym"
    root = ET.parse(icon).getroot()
    assert root.tag == f"{SVG_NS}svg", f"{ICON_FILE}: główny element musi być <svg> z xmlns SVG"
    assert root.get("viewBox") == "0 0 24 24", f"{ICON_FILE}: siatka ikon to viewBox=\"0 0 24 24\""
    for element in root.iter():
        name = element.tag.removeprefix(SVG_NS)
        assert name not in ("script", "foreignObject", "image", "use"), f"{ICON_FILE}: niedozwolony element <{name}>"
        for attribute in element.attrib:
            assert not attribute.lower().startswith("on"), f"{ICON_FILE}: niedozwolony atrybut {attribute}"
            assert not attribute.endswith("href"), f"{ICON_FILE}: ikona nie może odwoływać się do innych plików"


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


@pytest.mark.parametrize("lesson_dir", LESSON_DIRS, ids=lesson_name)
def test_lesson_text_rules(lesson_dir):
    for name in REQUIRED_FILES:
        forms = gendered_forms(read(lesson_dir / name))
        assert not forms, f"{name}: formy rodzajowe {forms} — zwracaj się do ucznia bez rodzaju"
    if lesson_dir not in LIVECODING_DIRS:
        lesson = read(lesson_dir / "lesson.md")
        pairs = mistake_pairs(lesson)
        assert pairs is not None and 3 <= pairs <= 5, f"„Typowe błędy”: potrzeba 3–5 par ❌ / ✅, jest {pairs}"
        assert lesson.index("## Typowe błędy") < lesson.index("## Zadanie"), "„Typowe błędy” mają być przed „Zadanie”"
    if lesson_dir not in TEST_WRITING_DIRS:
        issues = assertion_issues(read(lesson_dir / "test_solution.py"))
        assert not issues, f"test_solution.py: {issues}"


@pytest.mark.parametrize("lesson_dir", LESSON_DIRS, ids=lesson_name)
def test_code_examples_fit_the_theory_column(lesson_dir):
    for name in ("lesson.md", "hints.md"):
        long = long_code_lines(read(lesson_dir / name))
        assert not long, f"{name}: linie kodu dłuższe niż {MAX_CODE_LINE} znaki — przenieś komentarz nad linię: {long}"
