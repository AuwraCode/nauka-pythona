"""Tworzy szkielet nowej lekcji.

    make new-lesson MODULE=02 SLUG=listy TITLE="Listy"
    uv run python scripts/new_lesson.py 02 listy --title "Listy"

MODULE to numer modułu („02”), pełna nazwa folderu („02-struktury-danych”) albo sam slug.
Numer lekcji jest nadawany automatycznie (kolejny w module). Szkielet od razu przechodzi
`make check` (rozwiązanie przechodzi testy, starter je oblewa) — wystarczy podmienić
przykładową funkcję `double` na właściwe zadanie.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))  # skrypt leży w scripts/, a moduł app/ w katalogu projektu

from app.course import LIVECODING_MODULE, PUBLIC_MARKER, parse_folder_name  # noqa: E402

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

LESSON_MD = """\
# {title}

TODO: teoria z przykładami — co to jest, po co i jak tego użyć. Przy trudniejszych miejscach
pokaż wykonanie krok po kroku (wartości pośrednie, tabelka obrotów pętli).

```python
# TODO: przykład, który da się uruchomić
```
{mistakes}
## Zadanie

Napisz funkcję **`double(value)`**, która zwraca podwojoną liczbę: `double(4)` → `8`.
Jeśli `value` nie jest liczbą (`int` albo `float`, ale nie `bool`), zgłoś `TypeError`.

TODO: zastąp przykładową funkcję właściwym zadaniem i opisz przypadki brzegowe.
"""

STARTER_PY = '''\
# {title} — uzupełnij funkcje oznaczone TODO.


def double(value):
    """Zwraca podwojoną liczbę: double(4) -> 8. TypeError dla nie-liczb."""
    # TODO
    pass
'''

TEST_PY = '''\
import pytest

from solution import double

{public_comment}
{public_decorator}@pytest.mark.parametrize(("value", "expected"), [(4, 8), (0, 0), (-1.5, -3.0)])
def test_double(value, expected):
    result = double(value)
    assert result == expected, f"double({{value!r}}) powinno zwrócić {{expected!r}}, a zwróciło {{result!r}}"


@pytest.mark.parametrize("value", ["4", None, True])
def test_double_rejects_non_numbers(value):
    with pytest.raises(TypeError):
        double(value)
'''

MISTAKES_MD = """
## Typowe błędy

TODO: 3–5 typowych pomyłek przy tym temacie — każda z parą ❌ / ✅ i jednym zdaniem „dlaczego”.
Przykłady analogiczne do zadania, ale nie jego rozwiązanie.
"""

PUBLIC_COMMENT = (
    "# Testy z @pytest.mark.public to jawne przykłady z treści zadania — w Livecodingu można je\n"
    "# uruchamiać w trakcie. Pozostałe (ukryte) sprawdza dopiero zatwierdzenie.\n\n"
)

HINTS_MD = """\
## Podpowiedź 1

TODO: ogólny kierunek — jakiej konstrukcji albo funkcji wbudowanej użyć.

## Podpowiedź 2

TODO: kluczowy krok rozwiązania, konkretniej, ale bez gotowego kodu.
"""

SOLUTION_PY = '''\
# Rozwiązanie wzorcowe — {title}.


def double(value):
    """Zwraca podwojoną liczbę."""
    # bool sprawdzamy osobno, bo isinstance(True, int) zwraca True.
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"value musi być liczbą, a jest typu {{type(value).__name__}}")
    return value * 2
'''


def resolve_module(course_dir: Path, name: str) -> Path:
    modules = [p for p in sorted(course_dir.iterdir()) if p.is_dir() and parse_folder_name(p.name)]
    for module in modules:
        if name in (module.name, module.name[:2], parse_folder_name(module.name)):
            return module
    available = ", ".join(module.name for module in modules) or "(brak)"
    raise SystemExit(f"Nie ma modułu {name!r}. Dostępne: {available}")


def create_lesson(course_dir: Path, module_name: str, slug: str, title: str = "") -> Path:
    if not SLUG_RE.match(slug):
        raise SystemExit(f"Slug {slug!r}: tylko małe litery ASCII, cyfry i myślniki (np. listy, petle-for).")
    module = resolve_module(course_dir, module_name)
    lessons = [p for p in module.iterdir() if p.is_dir() and parse_folder_name(p.name)]
    if any(parse_folder_name(p.name) == slug for p in lessons):
        raise SystemExit(f"Lekcja o slugu {slug!r} już istnieje w {module.name}.")
    number = max((int(p.name[:2]) for p in lessons), default=0) + 1
    if number > 99:
        raise SystemExit("Moduł ma już 99 lekcji.")

    lesson_dir = module / f"{number:02d}-{slug}"
    lesson_dir.mkdir()
    title = title.strip() or slug.replace("-", " ").capitalize()
    public = parse_folder_name(module.name) == LIVECODING_MODULE  # moduł 10 potrzebuje testów jawnych
    files = {
        # W Livecodingu treść zadania nie może podpowiadać, więc bez „Typowych błędów”.
        "lesson.md": LESSON_MD.format(title=title, mistakes="" if public else MISTAKES_MD),
        "starter.py": STARTER_PY.format(title=title),
        "test_solution.py": TEST_PY.format(
            public_comment=PUBLIC_COMMENT if public else "",
            public_decorator=f"@pytest.mark.{PUBLIC_MARKER}\n" if public else "",
        ),
        "hints.md": HINTS_MD,
        "solution.py": SOLUTION_PY.format(title=title),
    }
    for name, content in files.items():
        (lesson_dir / name).write_text(content, encoding="utf-8")
    return lesson_dir


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Tworzy szkielet nowej lekcji w course/.")
    parser.add_argument("module", help='numer („02”), folder („02-struktury-danych”) albo slug modułu')
    parser.add_argument("slug", help="slug lekcji, np. listy")
    parser.add_argument("--title", default="", help="tytuł lekcji (domyślnie ze sluga)")
    parser.add_argument("--course-dir", type=Path, default=ROOT / "course")
    args = parser.parse_args(argv)
    if not args.module or not args.slug:
        parser.error('podaj moduł i slug, np.: make new-lesson MODULE=02 SLUG=listy TITLE="Listy"')

    lesson_dir = create_lesson(args.course_dir, args.module, args.slug, args.title)
    print(f"Utworzono {lesson_dir.relative_to(args.course_dir.parent)}/ (5 plików).")
    print("Podmień przykładową funkcję double na właściwe zadanie, potem: make check")


if __name__ == "__main__":
    main()
