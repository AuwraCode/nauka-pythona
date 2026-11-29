"""Odczyt struktury kursu z folderu course/.

Moduł to folder ``NN-slug`` z plikiem README.md, lekcja to jego podfolder ``NN-slug``
z plikiem lesson.md. ID lekcji składa się ze slugów bez numerów (np. ``podstawy/zmienne``),
więc zmiana numeracji folderów nie gubi postępu.

Kurs jest skanowany przy każdym żądaniu — nowa lekcja pojawia się po odświeżeniu strony.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from markdown_it import MarkdownIt

FOLDER_RE = re.compile(r"^(\d{2})-([a-z0-9]+(?:-[a-z0-9]+)*)$")
HINT_HEADING_RE = re.compile(r"^##\s.*$", re.MULTILINE)

LIVECODING_MODULE = "zadania-rekrutacyjne"  # slug modułu, z którego losuje Livecoding
PUBLIC_MARKER = "public"  # @pytest.mark.public = jawny test przykładowy w Livecodingu

_markdown = MarkdownIt("commonmark", {"html": False}).enable("table")


@dataclass(frozen=True)
class Lesson:
    id: str  # "podstawy/zmienne"
    slug: str
    module_slug: str
    title: str
    path: Path


@dataclass(frozen=True)
class Module:
    slug: str
    title: str
    path: Path
    lessons: tuple[Lesson, ...]


def parse_folder_name(name: str) -> str | None:
    """Zwraca slug z nazwy ``NN-slug`` albo None, jeśli nazwa nie pasuje do konwencji."""
    match = FOLDER_RE.match(name)
    return match.group(2) if match else None


def read_title(md_file: Path) -> str | None:
    """Tytuł = pierwsza niepusta linia pliku, jeśli ma postać ``# Tytuł``."""
    try:
        text = md_file.read_text(encoding="utf-8")
    except OSError:
        return None
    for line in text.splitlines():
        if line.strip():
            return line[2:].strip() if line.startswith("# ") else None
    return None


def scan_course(course_dir: Path) -> list[Module]:
    if not course_dir.is_dir():
        return []
    modules = []
    for module_dir in sorted(p for p in course_dir.iterdir() if p.is_dir()):
        module_slug = parse_folder_name(module_dir.name)
        if module_slug is None:
            continue
        lessons = []
        for lesson_dir in sorted(p for p in module_dir.iterdir() if p.is_dir()):
            slug = parse_folder_name(lesson_dir.name)
            if slug is None or not (lesson_dir / "lesson.md").is_file():
                continue
            lessons.append(
                Lesson(
                    id=f"{module_slug}/{slug}",
                    slug=slug,
                    module_slug=module_slug,
                    title=read_title(lesson_dir / "lesson.md") or lesson_dir.name,
                    path=lesson_dir,
                )
            )
        modules.append(
            Module(
                slug=module_slug,
                title=read_title(module_dir / "README.md") or module_dir.name,
                path=module_dir,
                lessons=tuple(lessons),
            )
        )
    return modules


def find_lesson(modules: list[Module], module_slug: str, lesson_slug: str) -> Lesson | None:
    for module in modules:
        if module.slug == module_slug:
            for lesson in module.lessons:
                if lesson.slug == lesson_slug:
                    return lesson
    return None


def module_of(modules: list[Module], lesson: Lesson) -> Module | None:
    return next((module for module in modules if module.slug == lesson.module_slug), None)


def lesson_by_id(modules: list[Module], lesson_id: str) -> Lesson | None:
    module_slug, _, lesson_slug = lesson_id.partition("/")
    return find_lesson(modules, module_slug, lesson_slug)


def next_lesson(modules: list[Module], lesson: Lesson) -> Lesson | None:
    """Następna lekcja w kolejności kursu (moduły bez lekcji są pomijane)."""
    ordered = [item for module in modules for item in module.lessons]
    ids = [item.id for item in ordered]
    if lesson.id not in ids:
        return None
    index = ids.index(lesson.id)
    return ordered[index + 1] if index + 1 < len(ordered) else None


def has_public_tests(lesson: Lesson) -> bool:
    path = lesson.path / "test_solution.py"
    return path.is_file() and f"pytest.mark.{PUBLIC_MARKER}" in path.read_text(encoding="utf-8")


def render_markdown(text: str) -> str:
    return _markdown.render(text)


def render_theory(lesson: Lesson) -> str:
    """lesson.md jako HTML, bez nagłówka z tytułem (strona pokazuje go osobno)."""
    text = (lesson.path / "lesson.md").read_text(encoding="utf-8")
    lines = text.lstrip().splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    return render_markdown("\n".join(lines))


def read_starter(lesson: Lesson) -> str:
    path = lesson.path / "starter.py"
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def split_hints(text: str) -> list[str]:
    """Dzieli hints.md na podpowiedzi — każda zaczyna się od nagłówka ``## ...``."""
    parts = HINT_HEADING_RE.split(text)
    return [part.strip() for part in parts[1:] if part.strip()]


def load_hints(lesson: Lesson) -> list[str]:
    path = lesson.path / "hints.md"
    return split_hints(path.read_text(encoding="utf-8")) if path.is_file() else []
