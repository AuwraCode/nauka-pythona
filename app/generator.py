"""„Zadanie od AI”: Claude układa nowe zadanie z materiału, który uczeń już przerobił.

Model dostaje zaliczone lekcje (tytuły i nagłówki ich teorii), listę lekcji jeszcze nieprzerobionych
i tytuły poprzednich zadań. Odpowiada JSON-em (structured outputs): treść, kod startowy, testy
pytest, rozwiązanie wzorcowe i podpowiedzi. Zanim zadanie trafi do ucznia, aplikacja sprawdza je
tak, jak `make check` sprawdza lekcje: rozwiązanie wzorcowe przechodzi testy, a starter je oblewa.
Gdy coś się nie zgadza, model dostaje raport z błędami i jedną szansę na poprawkę.

Testy i rozwiązanie to kod wygenerowany przez model, uruchamiany lokalnie tym samym runnerem
co lekcje (osobny proces, limit czasu, katalog tymczasowy).
"""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass

import anthropic

from app import course
from app.content_rules import MAX_CODE_LINE, assertion_issues, gendered_forms
from app.explain import ExplainError, client_for, current_model, describe_failure, translate_error
from app.runner import RunResult, run_tests

REPAIR_ROUNDS = 1  # ile razy model może poprawić zadanie, które nie przeszło kontroli
MIN_TESTS = 6
MAX_RECENT = 15  # tyle tytułów poprzednich zadań dostaje model, żeby się nie powtarzał
SKIPPED_HEADINGS = ("Typowe błędy", "Zadanie")


class GenerateError(ExplainError):
    """Nie udało się ułożyć zadania; komunikat jest gotowy do pokazania na stronie."""


@dataclass(frozen=True)
class Level:
    label: str  # na stronie
    summary: str  # na stronie, pod nazwą poziomu
    brief: str  # dla modelu


LEVELS = {
    "easy": Level(
        "Łatwe",
        "1–2 krótkie funkcje, jedno pojęcie naraz. Około 15 minut.",
        "1–2 krótkie funkcje (każda do ok. 10 linii), jedno pojęcie na funkcję, prosty przepływ, "
        "kilka oczywistych przypadków brzegowych (np. pusty napis). Ok. 15 minut pracy.",
    ),
    "medium": Level(
        "Średnie",
        "2–3 funkcje, kilka pojęć w jednym zadaniu. Około 25 minut.",
        "2–3 funkcje, z których każda łączy 2–3 pojęcia (np. pętla + warunki + napisy), "
        "przypadki brzegowe i walidacja danych, jeśli uczeń zna raise. Ok. 25 minut pracy.",
    ),
    "hard": Level(
        "Trudne",
        "3–4 funkcje, więcej przypadków brzegowych i chwila namysłu nad algorytmem. Około 40 minut.",
        "3–4 funkcje, w tym jedna wymagająca przemyślenia algorytmu (kilka kroków, stan w pętli), "
        "funkcje korzystające z siebie nawzajem, dużo przypadków brzegowych. Ok. 40 minut pracy.",
    ),
}

# Kolejność pól = kolejność generowania: rozwiązanie powstaje przed testami, żeby wartości
# oczekiwane wynikały z niego, a nie były zgadywane.
TASK_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "topics": {"type": "array", "items": {"type": "string"}},
        "statement": {"type": "string"},
        "solution_code": {"type": "string"},
        "test_code": {"type": "string"},
        "starter_code": {"type": "string"},
        "hints": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["title", "topics", "statement", "solution_code", "test_code", "starter_code", "hints"],
    "additionalProperties": False,
}

SYSTEM_PROMPT = f"""\
Układasz zadania programistyczne z Pythona 3.14 dla osoby, która uczy się z kursu „Nauka Pythona” \
(aplikacja w stylu boot.dev: treść zadania obok edytora, testy pytest jednym przyciskiem). \
Uczeń zna tylko to, co było w zaliczonych lekcjach — dostaniesz ich listę z tematami.

Najważniejsza zasada: zadanie da się rozwiązać wyłącznie tym, co uczeń już zna. Treść i rozwiązanie \
wzorcowe korzystają tylko z konstrukcji, typów, metod i modułów z przerobionych lekcji. Jeśli czegoś \
nie ma na liście (np. słowników, klas, wyjątków, list składanych, modułów biblioteki standardowej), \
nie wymagaj tego i nie używaj w rozwiązaniu. Lekcje z listy „jeszcze nieprzerobione” są zakazane. \
Wybierz 1–3 pojęcia z przerobionych lekcji i zbuduj wokół nich zadanie — najlepiej łącząc nowsze \
lekcje ze starszymi.

Pola odpowiedzi:
- title: krótki polski tytuł (do 60 znaków), bez numeru.
- topics: 2–4 krótkie nazwy ćwiczonych pojęć po polsku, np. "pętla for", "slicing napisów".
- statement: treść w Markdownie, po polsku. Najpierw 1–3 zdania kontekstu (realistyczna mini-historia: \
sklep, biblioteka, dziennik treningów…), potem sekcja `## Zadanie`. W niej każda funkcja jako punkt \
listy numerowanej: **`nazwa(argumenty)`** — co zwraca, 2–4 przykłady `wywołanie` → `wynik`, przypadki \
brzegowe (pusty napis lub lista, zero, wartości graniczne). Jeśli funkcja ma zgłaszać wyjątki, napisz \
dokładnie, kiedy `TypeError`, a kiedy `ValueError` (tylko gdy uczeń zna `raise`). Opisz każde zachowanie, \
które sprawdzają testy. Polecenia w trybie rozkazującym („Napisz funkcję…”, „Zwróć…”), bez form \
rodzajowych w zwrotach do ucznia (nigdy „zrobiłeś/zrobiłaś”, „powinieneś/powinnaś”). Nazwy w kodzie \
po angielsku. Linie w blokach kodu najwyżej {MAX_CODE_LINE} znaki.
- solution_code: plik solution.py — czyste, krótko skomentowane rozwiązanie wzorcowe, które przechodzi \
wszystkie testy i używa tylko rzeczy znanych uczniowi.
- test_code: plik test_solution.py dla pytesta: `import pytest` i `from solution import …`. Przypadki przez \
`@pytest.mark.parametrize`, razem 8–20: typowe, graniczne, puste dane i — jeśli treść je opisuje — złe dane \
przez `pytest.raises`. Każda asercja ma dokładnie taki kształt (wynik funkcji po lewej):
    result = add_vat(net)
    assert result == expected, f"add_vat({{net!r}}) powinno zwrócić {{expected!r}}, a zwróciło {{result!r}}"
Tekst wywołania w komunikacie zbuduj z argumentów testu. Floaty porównuj przez `pytest.approx`. \
Bez losowości, czasu, plików i sieci; bez zależności od kolejności, której treść nie definiuje; \
bez wartości na granicy zaokrąglenia (np. round(2.675, 2)).
- starter_code: plik solution.py dla ucznia: wszystkie funkcje z sygnaturą, docstringiem po polsku \
(jedno zdanie i przykład), komentarzem `# TODO` i `pass`. Bez kodu wykonywanego przy imporcie, \
bez input() i print().
- hints: 2–3 podpowiedzi w Markdownie, od ogólnej idei do prawie-kodu (szkielet z `...`), nigdy pełne \
rozwiązanie. Bez nagłówków i bez numerów — aplikacja sama je podpisze.

Aplikacja uruchomi testy, zanim pokaże zadanie: rozwiązanie wzorcowe musi przejść wszystkie, a starter \
oblać je na asercjach (jego funkcje zwracają None). Zanim odpowiesz, przejdź w myślach każdy przypadek \
testowy przez rozwiązanie wzorcowe.
"""


@dataclass(frozen=True)
class KnownLesson:
    module: str  # „01 — Podstawy”
    title: str
    topics: tuple[str, ...]  # nagłówki teorii


@dataclass(frozen=True)
class TaskDraft:
    title: str
    topics: list[str]
    statement: str
    solution_code: str
    test_code: str
    starter_code: str
    hints: list[str]


def lesson_topics(lesson: course.Lesson) -> tuple[str, ...]:
    """Nagłówki ``## `` teorii lekcji (bez „Typowe błędy” i „Zadanie”) — to, czego uczy lekcja."""
    text = (lesson.path / "lesson.md").read_text(encoding="utf-8")
    headings = [line[3:].strip() for line in text.splitlines() if line.startswith("## ")]
    return tuple(h for h in headings if not h.startswith(SKIPPED_HEADINGS))


def known_material(
    modules: list[course.Module], completed: set[str]
) -> tuple[list[KnownLesson], list[tuple[str, list[str]]]]:
    """(zaliczone lekcje z tematami, [(moduł, tytuły niezaliczonych lekcji)])."""
    known, unknown = [], []
    for module in modules:
        missing = []
        for lesson in module.lessons:
            if lesson.id in completed:
                known.append(KnownLesson(module.title, lesson.title, lesson_topics(lesson)))
            else:
                missing.append(lesson.title)
        if missing:
            unknown.append((module.title, missing))
    return known, unknown


def build_request(
    difficulty: str, known: list[KnownLesson], unknown: list[tuple[str, list[str]]], recent: list[str]
) -> str:
    level = LEVELS[difficulty]
    lines = [f"Poziom trudności: {level.label}. {level.brief}", "", "<przerobione_lekcje>"]
    module = None
    for lesson in known:
        if lesson.module != module:
            module = lesson.module
            lines.append(f"{module}:")
        topics = "; ".join(lesson.topics)
        lines.append(f"- {lesson.title}" + (f" — {topics}" if topics else ""))
    lines += ["</przerobione_lekcje>", "", "<jeszcze_nieprzerobione>"]
    lines += [f"- {title}: {'; '.join(titles)}" for title, titles in unknown]
    lines.append("</jeszcze_nieprzerobione>")
    if recent:
        lines += ["", "<poprzednie_zadania>", *[f"- {title}" for title in recent[:MAX_RECENT]], "</poprzednie_zadania>"]
        lines.append("Ułóż zadanie wyraźnie inne niż poprzednie (inny temat albo inna historia).")
    lines += ["", "Ułóż jedno nowe zadanie."]
    return "\n".join(lines)


def parse_draft(text: str) -> TaskDraft:
    try:
        data = json.loads(text)
        return TaskDraft(
            title=str(data["title"]).strip(),
            topics=[str(topic).strip() for topic in data["topics"] if str(topic).strip()],
            statement=str(data["statement"]).strip() + "\n",
            solution_code=str(data["solution_code"]),
            test_code=str(data["test_code"]),
            starter_code=str(data["starter_code"]),
            hints=[str(hint).strip() for hint in data["hints"] if str(hint).strip()],
        )
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        raise GenerateError("Claude zwrócił odpowiedź w złym formacie — spróbuj wygenerować jeszcze raz.") from exc


def _describe_run(result: RunResult) -> str:
    failures = [test for test in result.tests if test.outcome != "passed"][:6]
    lines = [result.summary] + [describe_failure(test) for test in failures]
    if not result.tests and result.output:
        lines.append(result.output[-1200:])
    return "\n".join(lines)


def validate_draft(draft: TaskDraft, run: Callable[..., RunResult] = run_tests) -> list[str]:
    """Lista problemów zadania (pusta = zadanie można pokazać). Uruchamia testy jak `make check`."""
    problems = []
    if not draft.title or "\n" in draft.title or len(draft.title) > 80:
        problems.append("title: jedna linia, do 60 znaków")
    if "## Zadanie" not in draft.statement:
        problems.append("statement: brak sekcji `## Zadanie`")
    if not 2 <= len(draft.hints) <= 3:
        problems.append(f"hints: potrzeba 2–3 podpowiedzi, jest {len(draft.hints)}")
    texts = [("statement", draft.statement)] + [(f"hints[{i}]", hint) for i, hint in enumerate(draft.hints)]
    for name, text in texts:
        forms = gendered_forms(text)
        if forms:
            problems.append(f"{name}: formy rodzajowe {forms} — przeredaguj bez rodzaju")
    for name in ("solution_code", "test_code", "starter_code"):
        try:
            compile(getattr(draft, name), name, "exec")
        except (SyntaxError, ValueError) as exc:
            problems.append(f"{name}: błąd składni: {exc}")
    if "from solution import" not in draft.test_code:
        problems.append("test_code: brak `from solution import …`")
    if problems:
        return problems  # bez poprawnego kodu nie ma sensu uruchamiać testów
    problems += [f"test_code: {issue}" for issue in assertion_issues(draft.test_code)]

    solved = run(draft.solution_code, draft.test_code)
    if solved.status != "passed":
        problems.append(f"solution_code nie przechodzi testów:\n{_describe_run(solved)}")
    elif solved.total < MIN_TESTS:
        problems.append(f"test_code: tylko {solved.total} przypadków, potrzeba co najmniej {MIN_TESTS}")
    started = run(draft.starter_code, draft.test_code)
    if started.status != "failed":
        problems.append(
            f"starter_code ma się importować i oblewać testy na asercjach, a wynik to {started.status}: "
            f"{started.summary}"
        )
    return problems


def repair_request(problems: list[str]) -> str:
    report = "\n".join(f"- {problem}" for problem in problems)
    return (
        "Uruchomiłem testy tego zadania i kontrola nie przeszła:\n"
        f"{report}\n\n"
        "Popraw zadanie i zwróć je ponownie w całości. Gdy testy nie zgadzają się z rozwiązaniem, "
        "sprawdź, która strona jest zgodna z treścią, i popraw drugą."
    )


Asker = Callable[[list[dict]], tuple[object, str]]


def claude_asker(api_key: str | None) -> Asker:
    """Funkcja wysyłająca rozmowę do Claude; zwraca (treść odpowiedzi do historii, tekst JSON)."""
    client = client_for(api_key)

    def ask(messages: list[dict]) -> tuple[object, str]:
        model = current_model()
        try:
            # Strumień: odpowiedź z rozumowaniem bywa długa, a strumień nie trafia na limit czasu połączenia.
            with client.messages.stream(
                model=model,
                max_tokens=32000,
                output_config={"effort": "medium", "format": {"type": "json_schema", "schema": TASK_SCHEMA}},
                system=[{"type": "text", "text": SYSTEM_PROMPT, "cache_control": {"type": "ephemeral"}}],
                messages=messages,
            ) as stream:
                response = stream.get_final_message()
        except (anthropic.AnthropicError, TypeError) as exc:
            raise translate_error(exc, model) from exc
        if response.stop_reason == "refusal":
            raise GenerateError("Model odmówił ułożenia zadania — spróbuj ponownie.")
        if response.stop_reason == "max_tokens":
            raise GenerateError("Odpowiedź modelu została ucięta — spróbuj ponownie.")
        text = "".join(block.text for block in response.content if block.type == "text")
        return response.content, text

    return ask


def generate_task(
    difficulty: str,
    known: list[KnownLesson],
    unknown: list[tuple[str, list[str]]],
    recent: list[str],
    api_key: str | None = None,
    *,
    ask: Asker | None = None,
    run: Callable[..., RunResult] = run_tests,
) -> TaskDraft:
    """Układa i sprawdza zadanie. Zgłasza GenerateError/ExplainError z czytelnym komunikatem."""
    if difficulty not in LEVELS:
        raise GenerateError(f"Nieznany poziom trudności: {difficulty}")
    ask = ask or claude_asker(api_key)
    messages: list[dict] = [{"role": "user", "content": build_request(difficulty, known, unknown, recent)}]
    for _ in range(1 + REPAIR_ROUNDS):
        content, text = ask(messages)
        draft = parse_draft(text)
        problems = validate_draft(draft, run)
        if not problems:
            return draft
        messages += [
            {"role": "assistant", "content": content},
            {"role": "user", "content": repair_request(problems)},
        ]
    raise GenerateError(
        "Claude ułożył zadanie, które nie przeszło kontroli (testy nie zgadzają się z rozwiązaniem). "
        "Spróbuj wygenerować jeszcze raz."
    )
