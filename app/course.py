"""Odczyt struktury kursu z folderu course/ i problemów z folderu problems/.

Moduł to folder ``NN-slug`` z plikiem README.md (i ikoną icon.svg), lekcja to jego podfolder
``NN-slug`` z plikiem lesson.md. ID lekcji składa się ze slugów bez numerów (np. ``podstawy/zmienne``),
więc zmiana numeracji folderów nie gubi postępu.

Problem (zakładka „Problemy”) to folder ``problems/NN-slug`` z plikiem problem.md i meta.toml
(poziom trudności, tematy, moduł kursu, po którym da się go rozwiązać).

Kurs i problemy są skanowane przy każdym żądaniu — nowa treść pojawia się po odświeżeniu strony.
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

from markdown_it import MarkdownIt

FOLDER_RE = re.compile(r"^(\d{2})-([a-z0-9]+(?:-[a-z0-9]+)*)$")
HINT_HEADING_RE = re.compile(r"^##\s.*$", re.MULTILINE)

LIVECODING_MODULE = "zadania-rekrutacyjne"  # slug modułu, z którego losuje Livecoding
PUBLIC_MARKER = "public"  # @pytest.mark.public = jawny test przykładowy w Livecodingu
ICON_FILE = "icon.svg"  # ikona modułu na liście lekcji

PROBLEM_FILE = "problem.md"  # treść problemu
PROBLEM_META = "meta.toml"  # difficulty, tags, requires
# Poziomy trudności w kolejności od najłatwiejszego; klucz to wartość `difficulty` w meta.toml.
DIFFICULTIES = {"easy": "Łatwe", "medium": "Średnie", "hard": "Trudne"}
# Słownik tematów problemów — `make check` pilnuje, żeby nie powstawały synonimy.
PROBLEM_TAGS = (
    "tablice",
    "napisy",
    "słowniki",
    "zbiory",
    "matematyka",
    "dwa wskaźniki",
    "okno przesuwne",
    "prefiksy",
    "stos",
    "kolejka",
    "sortowanie",
    "wyszukiwanie binarne",
    "rekurencja",
    "nawroty",
    "programowanie dynamiczne",
    "grafy",
    "kopiec",
    "zachłanne",
)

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
    icon: Path | None = None  # icon.svg modułu, jeśli istnieje


@dataclass(frozen=True)
class Problem:
    slug: str  # w adresach: lesson.html?problem=<slug>
    number: int  # kolejność na liście (z nazwy folderu)
    title: str
    path: Path
    difficulty: str  # klucz z DIFFICULTIES
    tags: tuple[str, ...]
    requires: str | None  # slug modułu kursu, po którym problem jest do zrobienia

    @property
    def key(self) -> str:
        """Klucz postępu w bazie — dwukropek nie występuje w ID lekcji, więc nic się nie pomiesza."""
        return f"problem:{self.slug}"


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
                icon=module_dir / ICON_FILE if (module_dir / ICON_FILE).is_file() else None,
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


def strip_title(text: str) -> str:
    """Markdown bez pierwszej linii ``# Tytuł`` (strona pokazuje tytuł osobno)."""
    lines = text.lstrip().splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    return "\n".join(lines)


def render_theory(lesson: Lesson) -> str:
    """lesson.md jako HTML, bez nagłówka z tytułem."""
    return render_markdown(strip_title((lesson.path / "lesson.md").read_text(encoding="utf-8")))


def read_starter(item: Lesson | Problem) -> str:
    path = item.path / "starter.py"
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def split_hints(text: str) -> list[str]:
    """Dzieli hints.md na podpowiedzi — każda zaczyna się od nagłówka ``## ...``."""
    parts = HINT_HEADING_RE.split(text)
    return [part.strip() for part in parts[1:] if part.strip()]


def load_hints(item: Lesson | Problem) -> list[str]:
    path = item.path / "hints.md"
    return split_hints(path.read_text(encoding="utf-8")) if path.is_file() else []


# --- problemy (zakładka „Problemy”) ---


def read_problem_meta(path: Path) -> dict:
    """meta.toml problemu; zgłasza ValueError z opisem, gdy plik jest niepoprawny."""
    try:
        with path.open("rb") as handle:
            meta = tomllib.load(handle)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise ValueError(f"{path.name}: {exc}") from exc
    if meta.get("difficulty") not in DIFFICULTIES:
        raise ValueError(f"{path.name}: difficulty musi być jednym z {list(DIFFICULTIES)}")
    tags = meta.get("tags", [])
    if not isinstance(tags, list) or not all(isinstance(tag, str) for tag in tags):
        raise ValueError(f"{path.name}: tags musi być listą napisów")
    requires = meta.get("requires")
    if requires is not None and not isinstance(requires, str):
        raise ValueError(f"{path.name}: requires musi być slugiem modułu kursu")
    return {"difficulty": meta["difficulty"], "tags": tuple(tags), "requires": requires}


def scan_problems(problems_dir: Path) -> list[Problem]:
    """Problemy w kolejności numerów folderów. Folder z błędnym meta.toml jest pomijany
    (`make check` pokaże, co w nim nie gra)."""
    if not problems_dir.is_dir():
        return []
    problems = []
    for folder in sorted(p for p in problems_dir.iterdir() if p.is_dir()):
        match = FOLDER_RE.match(folder.name)
        if match is None or not (folder / PROBLEM_FILE).is_file():
            continue
        try:
            meta = read_problem_meta(folder / PROBLEM_META)
        except ValueError:
            continue
        problems.append(
            Problem(
                slug=match.group(2),
                number=int(match.group(1)),
                title=read_title(folder / PROBLEM_FILE) or folder.name,
                path=folder,
                **meta,
            )
        )
    return problems


def find_problem(problems: list[Problem], slug: str) -> Problem | None:
    return next((problem for problem in problems if problem.slug == slug), None)


def next_problem(problems: list[Problem], problem: Problem) -> Problem | None:
    """Następny problem na liście (po numerach folderów)."""
    slugs = [item.slug for item in problems]
    index = slugs.index(problem.slug) if problem.slug in slugs else len(slugs)
    return problems[index + 1] if index + 1 < len(problems) else None


def render_problem(problem: Problem) -> str:
    return render_markdown(strip_title((problem.path / PROBLEM_FILE).read_text(encoding="utf-8")))
