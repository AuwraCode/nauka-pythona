"""Zadania od AI: kontrola zadań ułożonych przez model, pętla poprawki i API.

Żaden test nie łączy się z Claude — model zastępują funkcje zwracające gotowe odpowiedzi.
"""

import json
from dataclasses import asdict, replace
from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import course, generator
from app.explain import ExplainError
from app.generator import GenerateError, TaskDraft, build_request, generate_task, known_material, validate_draft
from app.server import NO_KNOWN_LESSONS, create_app

ROOT = Path(__file__).resolve().parent.parent
LESSON_DIR = ROOT / "course" / "01-podstawy" / "01-zmienne"
LESSON = "/api/lessons/podstawy/zmienne"


def read(name: str) -> str:
    return (LESSON_DIR / name).read_text(encoding="utf-8")


def good_draft(**changes) -> TaskDraft:
    """Spójne zadanie: testy, rozwiązanie i starter z lekcji 01-01."""
    draft = TaskDraft(
        title="Paragon w kawiarni",
        topics=["f-stringi", "konwersje"],
        statement="Kawiarnia drukuje paragony.\n\n## Zadanie\n\n1. **`gross_price(net, vat_rate)`** — cena brutto.\n",
        solution_code=read("solution.py"),
        test_code=read("test_solution.py"),
        starter_code=read("starter.py"),
        hints=["Pomnóż cenę netto przez `1 + vat_rate`.", "Kwotę sformatuj przez `:.2f`."],
    )
    return replace(draft, **changes)


def as_json(draft: TaskDraft) -> str:
    return json.dumps(asdict(draft), ensure_ascii=False)


class FakeAsk:
    """Zastępuje Claude: zwraca kolejne odpowiedzi i zapamiętuje rozmowy."""

    def __init__(self, *drafts: TaskDraft) -> None:
        self.answers = [as_json(draft) for draft in drafts]
        self.calls = []

    def __call__(self, messages):
        self.calls.append([dict(message) for message in messages])
        text = self.answers[min(len(self.calls), len(self.answers)) - 1]
        return [{"type": "text", "text": text}], text


# --- kontrola zadania ---


def test_consistent_task_passes_validation():
    assert validate_draft(good_draft()) == []


@pytest.mark.parametrize(
    ("changes", "expected"),
    [
        ({"solution_code": read("starter.py")}, "solution_code nie przechodzi testów"),
        ({"starter_code": read("solution.py")}, "starter_code ma się importować i oblewać testy"),
        ({"test_code": read("test_solution.py").replace("powinno zwrócić", "zwraca")}, "powinno zwrócić"),
    ],
)
def test_validation_runs_the_tests(changes, expected):
    problems = validate_draft(good_draft(**changes))
    assert any(expected in problem for problem in problems), problems


def test_format_problems_are_reported_without_running_tests():
    def never_run(*args, **kwargs):
        raise AssertionError("testy nie powinny się uruchomić")

    draft = good_draft(
        statement="Bez sekcji z zadaniem.\n",
        hints=["Na pewno już to zrobiłeś."],
        test_code="def test_x(:\n",
    )
    problems = validate_draft(draft, run=never_run)
    assert any("## Zadanie" in problem for problem in problems)
    assert any("2–3 podpowiedzi" in problem for problem in problems)
    assert any("zrobiłeś" in problem for problem in problems)
    assert any("test_code: błąd składni" in problem for problem in problems)


# --- generowanie z jedną poprawką ---


def test_generation_asks_for_a_fix_and_returns_the_corrected_task():
    broken = good_draft(solution_code=read("starter.py"))
    ask = FakeAsk(broken, good_draft())
    draft = generate_task("easy", [], [], [], ask=ask)
    assert draft == good_draft()
    assert len(ask.calls) == 2
    repair = ask.calls[1][-1]["content"]
    assert repair.startswith("Uruchomiłem testy tego zadania i kontrola nie przeszła")
    assert "solution_code nie przechodzi testów" in repair
    assert ask.calls[1][-2]["role"] == "assistant"  # poprzednia odpowiedź modelu zostaje w rozmowie


def test_generation_gives_up_after_one_fix():
    ask = FakeAsk(good_draft(solution_code=read("starter.py")))
    with pytest.raises(GenerateError, match="nie przeszło kontroli"):
        generate_task("hard", [], [], [], ask=ask)
    assert len(ask.calls) == 2


def test_invalid_json_from_the_model_is_a_readable_error():
    with pytest.raises(GenerateError, match="złym formacie"):
        generate_task("easy", [], [], [], ask=lambda messages: ([], "to nie JSON"))


# --- co wie Claude ---


def test_request_lists_completed_lessons_and_forbids_the_rest():
    modules = course.scan_course(ROOT / "course")
    known, unknown = known_material(modules, {"podstawy/zmienne", "podstawy/operatory"})
    assert [lesson.title for lesson in known] == ["Zmienne, typy i konwersje", "Operatory i liczby"]
    assert "Typy" in known[0].topics and not any("Typowe błędy" in topic for topic in known[0].topics)
    assert unknown[0][0] == "01 — Podstawy" and "Instrukcje warunkowe" in unknown[0][1]

    request = build_request("medium", known, unknown, ["Stare zadanie"])
    przerobione = request.split("<przerobione_lekcje>")[1].split("</przerobione_lekcje>")[0]
    assert "Zmienne, typy i konwersje — " in przerobione and "Struktury danych" not in przerobione
    assert "Poziom trudności: Średnie." in request
    assert "- Stare zadanie" in request


# --- API ---


class FakeGenerator:
    def __init__(self, draft: TaskDraft | None = None, error: str = "") -> None:
        self.draft = draft or good_draft()
        self.error = error
        self.calls = []

    def __call__(self, difficulty, known, unknown, recent, api_key=None):
        self.calls.append({"difficulty": difficulty, "known": known, "recent": recent, "api_key": api_key})
        if self.error:
            raise ExplainError(self.error)
        return self.draft


def make_client(tmp_path: Path, task_generator) -> TestClient:
    app = create_app(db_path=tmp_path / "progress.db", task_generator=task_generator, today=lambda: date(2026, 11, 30))
    client = TestClient(app, base_url="http://127.0.0.1")
    client.headers["X-Learn"] = "1"
    return client


def test_generating_needs_at_least_one_completed_lesson(tmp_path):
    fake = FakeGenerator()
    client = make_client(tmp_path, fake)
    response = client.post("/api/ai/tasks", json={"difficulty": "easy"})
    assert (response.status_code, response.json()["detail"]) == (409, NO_KNOWN_LESSONS)
    assert fake.calls == []
    assert client.get("/api/ai").json()["known"] == {"lessons": 0, "modules": []}


def test_generated_task_is_solved_like_a_lesson(tmp_path):
    fake = FakeGenerator()
    client = make_client(tmp_path, fake)
    assert client.post(f"{LESSON}/run", json={"code": read("solution.py")}).json()["status"] == "passed"

    created = client.post("/api/ai/tasks", json={"difficulty": "medium"}).json()
    assert created == {"id": 1, "href": "lesson.html?ai=1"}
    call = fake.calls[0]
    assert (call["difficulty"], call["api_key"], call["recent"]) == ("medium", None, [])
    assert [lesson.title for lesson in call["known"]] == ["Zmienne, typy i konwersje"]

    base = "/api/ai/tasks/1"
    task = client.get(base).json()
    assert (task["kind"], task["title"], task["difficulty_label"]) == ("ai", "Paragon w kawiarni", "Średnie")
    assert task["section"] == {"title": "Zadania od AI", "href": "ai.html"}
    assert task["topics"] == ["f-stringi", "konwersje"]
    assert (task["hints"], task["hints_total"]) == ([], 2)
    secret = [line.strip() for line in read("solution.py").splitlines() if "round(" in line and "return" in line]
    assert secret and not any(line in json.dumps(task, ensure_ascii=False) for line in secret)

    assert client.post(f"{base}/run", json={"code": read("starter.py")}).json()["status"] == "failed"
    assert client.get(f"{base}/solution").status_code == 403
    result = client.post(f"{base}/run", json={"code": read("solution.py")}).json()
    assert (result["status"], result["newly_completed"]) == ("passed", True)
    assert client.get(f"{base}/solution").json()["code"] == read("solution.py")

    overview = client.get("/api/ai").json()
    assert overview["known"] == {"lessons": 1, "modules": [{"title": "01 — Podstawy", "lessons": ["Zmienne, typy i konwersje"]}]}
    assert [(t["title"], t["completed"], t["href"]) for t in overview["tasks"]] == [("Paragon w kawiarni", True, "lesson.html?ai=1")]
    assert client.get("/api/dashboard").json()["ai"] == {"generated": 1, "completed": 1, "known_lessons": 1}

    # Kolejne zadanie: model dostaje tytuły poprzednich, żeby się nie powtarzał.
    client.post("/api/ai/tasks", json={"difficulty": "easy"})
    assert fake.calls[1]["recent"] == ["Paragon w kawiarni"]


def test_generator_errors_are_readable_and_nothing_is_saved(tmp_path):
    client = make_client(tmp_path, FakeGenerator(error="Brak klucza Anthropic API — wklej go w Ustawieniach."))
    client.post(f"{LESSON}/run", json={"code": read("solution.py")})
    response = client.post("/api/ai/tasks", json={"difficulty": "hard"})
    assert (response.status_code, response.json()["detail"]) == (503, "Brak klucza Anthropic API — wklej go w Ustawieniach.")
    assert client.get("/api/ai").json()["tasks"] == []


def test_ai_task_requests_are_validated(tmp_path):
    client = make_client(tmp_path, FakeGenerator())
    assert client.post("/api/ai/tasks", json={"difficulty": "ekstremalne"}).status_code == 422
    assert client.get("/api/ai/tasks/999").status_code == 404
    assert client.get("/api/ai/tasks/abc").status_code == 422
    del client.headers["X-Learn"]
    assert client.post("/api/ai/tasks", json={"difficulty": "easy"}).status_code == 403


def test_levels_are_described_for_the_page(tmp_path):
    levels = make_client(tmp_path, FakeGenerator()).get("/api/ai").json()["levels"]
    assert [level["id"] for level in levels] == list(generator.LEVELS) == ["easy", "medium", "hard"]
    assert all(level["label"] and level["summary"] for level in levels)
