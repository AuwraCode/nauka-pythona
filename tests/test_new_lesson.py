"""Testy generatora szkieletu lekcji (scripts/new_lesson.py, `make new-lesson`)."""

import subprocess
import sys
from pathlib import Path

import pytest

from app.course import PUBLIC_MARKER, read_title, split_hints
from app.runner import run_tests

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "new_lesson.py"


def new_lesson(course_dir: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args, "--course-dir", str(course_dir)],
        capture_output=True,
        text=True,
    )


@pytest.fixture
def course_dir(tmp_path: Path) -> Path:
    for name in ("02-struktury-danych", "10-zadania-rekrutacyjne"):
        (tmp_path / "course" / name).mkdir(parents=True)
        (tmp_path / "course" / name / "README.md").write_text(f"# {name}\n", encoding="utf-8")
    return tmp_path / "course"


def test_skeleton_passes_content_checks(course_dir):
    result = new_lesson(course_dir, "02", "listy", "--title", "Listy")
    assert result.returncode == 0, result.stderr
    lesson = course_dir / "02-struktury-danych" / "01-listy"
    assert sorted(p.name for p in lesson.iterdir()) == [
        "hints.md",
        "lesson.md",
        "solution.py",
        "starter.py",
        "test_solution.py",
    ]
    assert read_title(lesson / "lesson.md") == "Listy"
    assert 2 <= len(split_hints((lesson / "hints.md").read_text(encoding="utf-8"))) <= 3
    tests = lesson / "test_solution.py"
    assert run_tests((lesson / "solution.py").read_text(encoding="utf-8"), tests).status == "passed"
    assert run_tests((lesson / "starter.py").read_text(encoding="utf-8"), tests).status == "failed"
    assert PUBLIC_MARKER not in tests.read_text(encoding="utf-8")  # zwykły moduł: bez testów jawnych
    assert "## Typowe błędy" in (lesson / "lesson.md").read_text(encoding="utf-8")


def test_numbers_are_assigned_and_module_can_be_given_by_name(course_dir):
    assert new_lesson(course_dir, "02-struktury-danych", "listy").returncode == 0
    assert new_lesson(course_dir, "struktury-danych", "krotki").returncode == 0
    names = sorted(p.name for p in (course_dir / "02-struktury-danych").iterdir() if p.is_dir())
    assert names == ["01-listy", "02-krotki"]
    assert read_title(course_dir / "02-struktury-danych" / "01-listy" / "lesson.md") == "Listy"  # tytuł ze sluga


def test_livecoding_skeleton_has_public_tests(course_dir):
    assert new_lesson(course_dir, "10", "anagramy").returncode == 0
    lesson = course_dir / "10-zadania-rekrutacyjne" / "01-anagramy"
    tests = lesson / "test_solution.py"
    solution = (lesson / "solution.py").read_text(encoding="utf-8")
    public = run_tests(solution, tests, marker=PUBLIC_MARKER)
    assert public.status == "passed"
    assert public.total < run_tests(solution, tests).total
    # Treść zadania z Livecodingu nie może podpowiadać — bez sekcji „Typowe błędy”.
    assert "## Typowe błędy" not in (lesson / "lesson.md").read_text(encoding="utf-8")


@pytest.mark.parametrize(
    ("args", "message"),
    [
        (("02", "Listy"), "małe litery"),  # niedozwolony slug
        (("99", "listy"), "Nie ma modułu"),
        (("", ""), "podaj moduł i slug"),
    ],
)
def test_invalid_arguments_are_rejected(course_dir, args, message):
    result = new_lesson(course_dir, *args)
    assert result.returncode != 0
    assert message in result.stderr + result.stdout


def test_duplicate_slug_is_rejected(course_dir):
    assert new_lesson(course_dir, "02", "listy").returncode == 0
    result = new_lesson(course_dir, "02", "listy")
    assert result.returncode != 0
    assert "już istnieje" in result.stderr
