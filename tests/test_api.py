"""Testy API — TestClient + tymczasowa baza (prawdziwy postęp nie jest dotykany)."""

import shutil
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import course, server
from app.server import create_app

ROOT = Path(__file__).resolve().parent.parent
COURSE = ROOT / "course"
LESSON_DIR = COURSE / "01-podstawy" / "01-zmienne"
TASK_DIR = COURSE / "10-zadania-rekrutacyjne" / "01-nawiasy"
LESSON = "/api/lessons/podstawy/zmienne"
TODAY = date(2026, 11, 29)
START = datetime(2026, 11, 29, 12, 0, 0).astimezone()


class Clock:
    """Sterowany zegar dla testów Livecodingu."""

    def __init__(self, start: datetime) -> None:
        self.current = start

    def __call__(self) -> datetime:
        return self.current

    def advance(self, **delta) -> None:
        self.current += timedelta(**delta)


def make_client(db_path: Path, course_dir: Path = COURSE, today: date = TODAY, now=None) -> TestClient:
    app = create_app(course_dir=course_dir, db_path=db_path, today=lambda: today, now=now or Clock(START))
    client = TestClient(app, base_url="http://127.0.0.1")
    client.headers["X-Learn"] = "1"
    return client


@pytest.fixture
def client(tmp_path: Path) -> TestClient:
    return make_client(tmp_path / "progress.db")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def all_strings(value):
    """Wszystkie napisy z odpowiedzi JSON — do sprawdzania, czy coś nie wyciekło."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from all_strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from all_strings(item)


def make_fake_course(tmp_path: Path, tasks: int) -> Path:
    """Kurs z jednym modułem 10 i `tasks` zadaniami (kopie zadania „nawiasy”)."""
    module = tmp_path / "course" / "10-zadania-rekrutacyjne"
    module.mkdir(parents=True)
    (module / "README.md").write_text("# 10 — Zadania rekrutacyjne\n", encoding="utf-8")
    for number in range(1, tasks + 1):
        shutil.copytree(TASK_DIR, module / f"{number:02d}-zadanie-{number}")
    return tmp_path / "course"


# --- lista, lekcje, zaliczanie ---


def test_index_page_is_served(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Nauka Pythona" in response.text


def test_frontend_files_are_always_revalidated(client):
    # Po zmianach w CSS/JS przeglądarka nie może pokazywać starej wersji z pamięci podręcznej.
    for path in ("/", "/style.css", "/common.js", "/lesson.html"):
        assert client.get(path).headers["cache-control"] == "no-cache", path


def test_course_lists_modules_and_lessons(client):
    data = client.get("/api/course").json()
    assert [m["slug"] for m in data["modules"]][0] == "podstawy"
    assert data["modules"][0]["lessons"][0] == {
        "id": "podstawy/zmienne",
        "title": "Zmienne, typy i konwersje",
        "completed": False,
    }
    assert data["modules"][0]["icon"] == "/api/modules/podstawy/icon.svg"
    total = sum(len(m["lessons"]) for m in data["modules"])
    assert data["stats"] == {"completed": 0, "total": total, "streak": 0}
    assert data["livecoding_available"] is True


def test_module_icon_is_served_as_inert_svg(client):
    response = client.get("/api/modules/podstawy/icon.svg")
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/svg+xml"
    assert response.content == (COURSE / "01-podstawy" / "icon.svg").read_bytes()
    # Otwarta bezpośrednio ikona nie może uruchomić skryptu w kontekście aplikacji.
    assert response.headers["content-security-policy"].startswith("default-src 'none'")
    assert response.headers["x-content-type-options"] == "nosniff"


def test_module_without_icon_and_unknown_modules(tmp_path):
    client = make_client(tmp_path / "progress.db", course_dir=make_fake_course(tmp_path, tasks=1))
    assert client.get("/api/course").json()["modules"][0]["icon"] is None
    assert client.get("/api/modules/zadania-rekrutacyjne/icon.svg").status_code == 404
    assert client.get("/api/modules/nie-ma-takiego/icon.svg").status_code == 404
    assert client.get("/api/modules/..%2F..%2Fapp/icon.svg").status_code == 404


def test_full_lesson_flow(client):
    starter, solution = read(LESSON_DIR / "starter.py"), read(LESSON_DIR / "solution.py")
    lesson = client.get(LESSON).json()
    assert lesson["starter_code"] == starter
    assert lesson["completed"] is False
    assert lesson["kind"] == "lesson"
    assert lesson["section"] == {"title": "01 — Podstawy", "href": "course.html#podstawy"}

    # Kod startowy → czerwone testy, lekcja niezaliczona, rozwiązanie zablokowane.
    result = client.post(f"{LESSON}/run", json={"code": starter}).json()
    assert (result["status"], result["completed"], result["newly_completed"]) == ("failed", False, False)
    assert result["passed"] < result["total"]
    assert client.get(f"{LESSON}/solution").status_code == 403

    # Dobre rozwiązanie → zielone, zaliczenie, rozwiązanie odblokowane.
    result = client.post(f"{LESSON}/run", json={"code": solution}).json()
    assert (result["status"], result["completed"], result["newly_completed"]) == ("passed", True, True)
    response = client.get(f"{LESSON}/solution")
    assert response.status_code == 200
    assert response.json()["code"] == solution

    # Zaliczenie jest trwałe — późniejsze złe uruchomienie go nie cofa.
    result = client.post(f"{LESSON}/run", json={"code": starter}).json()
    assert (result["status"], result["completed"], result["newly_completed"]) == ("failed", True, False)

    data = client.get("/api/course").json()
    assert data["stats"]["completed"] == 1
    assert data["stats"]["streak"] == 1
    assert data["modules"][0]["lessons"][0]["completed"] is True


def test_solution_and_hidden_hints_do_not_leak_before_unlock(client):
    starter, solution, theory = (read(LESSON_DIR / name) for name in ("starter.py", "solution.py", "lesson.md"))
    secret_lines = [
        line.strip()
        for line in solution.splitlines()
        if len(line.strip()) > 15 and line.strip() not in starter and line.strip() not in theory
    ]
    assert secret_lines, "rozwiązanie powinno mieć linie, których nie ma w starterze"
    hints = course.split_hints(read(LESSON_DIR / "hints.md"))
    hidden_hints = [course.render_markdown(hint) for hint in hints[1:]]

    client.post(f"{LESSON}/hints/1")
    responses = [
        client.get("/api/course"),
        client.get(LESSON),
        client.post(f"{LESSON}/run", json={"code": starter}),
        client.get(f"{LESSON}/solution"),
    ]
    for response in responses:
        strings = list(all_strings(response.json()))
        for secret in secret_lines + hidden_hints:
            assert not any(secret in s for s in strings), f"wyciekło: {secret!r}"


def test_hints_are_revealed_one_at_a_time_and_persisted(client, tmp_path):
    lesson = client.get(LESSON).json()
    assert (lesson["hints"], lesson["hints_total"]) == ([], 3)

    assert client.post(f"{LESSON}/hints/2").status_code == 409  # nie można przeskoczyć
    assert len(client.post(f"{LESSON}/hints/1").json()["hints"]) == 1
    assert len(client.post(f"{LESSON}/hints/1").json()["hints"]) == 1  # powtórka nic nie zmienia
    assert len(client.post(f"{LESSON}/hints/2").json()["hints"]) == 2
    assert client.post(f"{LESSON}/hints/4").status_code == 404

    # Nowa instancja aplikacji na tej samej bazie widzi zapisany postęp.
    again = make_client(tmp_path / "progress.db")
    assert len(again.get(LESSON).json()["hints"]) == 2


def test_streak_counts_any_test_run(tmp_path):
    db = tmp_path / "progress.db"
    for day in (date(2026, 11, 27), date(2026, 11, 28)):
        make_client(db, today=day).post(f"{LESSON}/run", json={"code": "x = 1\n"})  # błąd importu też się liczy
    assert make_client(db, today=date(2026, 11, 29)).get("/api/course").json()["stats"]["streak"] == 2
    assert make_client(db, today=date(2026, 11, 30)).get("/api/course").json()["stats"]["streak"] == 0


# --- autozapis wersji roboczej ---


def test_draft_is_saved_and_restored(client, tmp_path):
    assert client.get(LESSON).json()["draft_code"] is None  # jeszcze nic nie pisano
    assert client.put(f"{LESSON}/draft", json={"code": "x = 1  # mój kod\n"}).json() == {"saved": True}
    assert client.put(f"{LESSON}/draft", json={"code": "x = 2  # poprawka\n"}).status_code == 200
    assert client.get(LESSON).json()["draft_code"] == "x = 2  # poprawka\n"
    # Wersja robocza przetrwa restart aplikacji.
    assert make_client(tmp_path / "progress.db").get(LESSON).json()["draft_code"] == "x = 2  # poprawka\n"


def test_draft_rejects_unknown_lesson_missing_header_and_huge_code(client):
    assert client.put("/api/lessons/podstawy/nie-ma-takiej/draft", json={"code": "x"}).status_code == 404
    assert client.put(f"{LESSON}/draft", json={"code": "#" * (64 * 1024 + 1)}).status_code == 422
    del client.headers["X-Learn"]
    assert client.put(f"{LESSON}/draft", json={"code": "x"}).status_code == 403


# --- następna lekcja i konfiguracja ---


def make_course_with_gap(tmp_path: Path) -> Path:
    """Kurs niezależny od prawdziwej treści: 2 lekcje, pusty moduł, 1 lekcja."""
    root = tmp_path / "course"
    for folder, lessons in (("01-pierwszy", ["01-a", "02-b"]), ("02-pusty", []), ("03-trzeci", ["01-c"])):
        module = root / folder
        module.mkdir(parents=True)
        (module / "README.md").write_text(f"# {folder}\n", encoding="utf-8")
        for lesson in lessons:
            shutil.copytree(LESSON_DIR, module / lesson)
    return root


@pytest.mark.parametrize(
    ("lesson_path", "expected"),
    [
        ("pierwszy/a", "pierwszy/b"),
        ("pierwszy/b", "trzeci/c"),  # moduły bez lekcji są pomijane
        ("trzeci/c", None),  # ostatnia lekcja kursu
    ],
)
def test_next_lesson(tmp_path, lesson_path, expected):
    client = make_client(tmp_path / "progress.db", course_dir=make_course_with_gap(tmp_path))
    following = client.get(f"/api/lessons/{lesson_path}").json()["next"]
    if expected is None:
        assert following is None
    else:
        assert following["href"] == f"lesson.html?id={expected.replace('/', '%2F')}"
        assert following["label"] == "Następna lekcja"


def test_config_prefers_local_monaco(client, tmp_path, monkeypatch):
    monkeypatch.setattr(server, "LOCAL_MONACO", tmp_path / "vs")
    assert client.get("/api/config").json() == {"monaco_vs": server.MONACO_CDN}
    (tmp_path / "vs").mkdir()
    (tmp_path / "vs" / "loader.js").write_text("// loader", encoding="utf-8")
    assert client.get("/api/config").json() == {"monaco_vs": "/vendor/monaco/vs"}


# --- Livecoding ---


def test_livecoding_start_has_no_hints_or_solution(client):
    data = client.post("/api/livecoding/start").json()
    assert data["id"].startswith("zadania-rekrutacyjne/")
    assert set(data) == {
        "attempt_id",
        "id",
        "title",
        "theory_html",
        "starter_code",
        "duration_s",
        "deadline",
        "has_public_tests",
    }
    assert data["duration_s"] == 30 * 60
    assert data["has_public_tests"] is True
    assert datetime.fromisoformat(data["deadline"]) == START + timedelta(minutes=30)


def test_livecoding_sample_tests_submit_and_history(tmp_path):
    clock = Clock(START)
    client = make_client(tmp_path / "progress.db", course_dir=make_fake_course(tmp_path, tasks=1), now=clock)
    starter, solution = read(TASK_DIR / "starter.py"), read(TASK_DIR / "solution.py")
    attempt = client.post("/api/livecoding/start").json()["attempt_id"]

    # Testy przykładowe: tylko jawne, nic się nie zalicza.
    sample = client.post(f"/api/livecoding/{attempt}/run", json={"code": starter}).json()
    assert sample["status"] == "failed"
    public_total = sample["total"]
    assert public_total == 7  # 4 + 3 przykłady z treści zadania
    clock.advance(minutes=10)
    sample = client.post(f"/api/livecoding/{attempt}/run", json={"code": solution}).json()
    assert (sample["status"], sample["total"]) == ("passed", public_total)
    assert client.get("/api/course").json()["stats"]["completed"] == 0

    # Zatwierdzenie: pełny zestaw (także ukryte), zaliczenie, wpis w historii.
    clock.advance(minutes=2, seconds=5)
    result = client.post(f"/api/livecoding/{attempt}/submit", json={"code": solution}).json()
    assert result["status"] == "passed"
    assert result["total"] > public_total
    assert (result["completed"], result["newly_completed"]) == (True, True)
    assert result["attempt"]["state"] == "passed"
    assert result["attempt"]["duration_s"] == 12 * 60 + 5
    assert result["attempt"]["sample_runs"] == 2

    # Zakończonej próby nie da się zatwierdzić ponownie ani testować dalej.
    assert client.post(f"/api/livecoding/{attempt}/submit", json={"code": solution}).status_code == 409
    assert client.post(f"/api/livecoding/{attempt}/run", json={"code": solution}).status_code == 409

    history = client.get("/api/livecoding/history").json()
    assert history["available"] is True
    assert len(history["attempts"]) == 1
    entry = history["attempts"][0]
    assert entry["title"] == "Nawiasy"
    assert (entry["state"], entry["tests_passed"], entry["tests_total"]) == ("passed", result["total"], result["total"])


def test_livecoding_time_limit(tmp_path):
    clock = Clock(START)
    client = make_client(tmp_path / "progress.db", course_dir=make_fake_course(tmp_path, tasks=1), now=clock)
    starter = read(TASK_DIR / "starter.py")
    attempt = client.post("/api/livecoding/start").json()["attempt_id"]

    clock.advance(minutes=31)
    response = client.post(f"/api/livecoding/{attempt}/run", json={"code": starter})
    assert response.status_code == 409
    assert "Czas minął" in response.json()["detail"]

    # Spóźnione zatwierdzenie jest przyjmowane, ale czas jest ucięty do limitu.
    result = client.post(f"/api/livecoding/{attempt}/submit", json={"code": starter, "time_up": True}).json()
    assert result["status"] == "failed"
    assert (result["attempt"]["state"], result["attempt"]["duration_s"], result["attempt"]["time_up"]) == (
        "failed",
        30 * 60,
        True,
    )


def test_livecoding_history_marks_in_progress_and_abandoned_attempts(tmp_path):
    clock = Clock(START)
    client = make_client(tmp_path / "progress.db", course_dir=make_fake_course(tmp_path, tasks=1), now=clock)
    client.post("/api/livecoding/start")
    clock.advance(minutes=5)
    assert client.get("/api/livecoding/history").json()["attempts"][0]["state"] == "in_progress"
    clock.advance(minutes=40)  # nikt nie zatwierdził — strona zamknięta albo odświeżona
    entry = client.get("/api/livecoding/history").json()["attempts"][0]
    assert (entry["state"], entry["finished"], entry["duration_s"]) == ("abandoned", False, None)


def test_livecoding_prefers_unsolved_tasks(tmp_path):
    client = make_client(tmp_path / "progress.db", course_dir=make_fake_course(tmp_path, tasks=2))
    solution = read(TASK_DIR / "solution.py")
    passed = client.post("/api/lessons/zadania-rekrutacyjne/zadanie-1/run", json={"code": solution}).json()
    assert passed["status"] == "passed"
    picks = {client.post("/api/livecoding/start").json()["id"] for _ in range(15)}
    assert picks == {"zadania-rekrutacyjne/zadanie-2"}


def test_livecoding_without_tasks(tmp_path):
    client = make_client(tmp_path / "progress.db", course_dir=make_fake_course(tmp_path, tasks=0))
    response = client.post("/api/livecoding/start")
    assert response.status_code == 404
    assert "nie ma jeszcze zadań" in response.json()["detail"]
    assert client.get("/api/livecoding/history").json() == {"available": False, "duration_s": 1800, "attempts": []}
    assert client.get("/api/course").json()["livecoding_available"] is False


def test_livecoding_unknown_attempt(client):
    assert client.post("/api/livecoding/999/run", json={"code": "x"}).status_code == 404
    assert client.post("/api/livecoding/999/submit", json={"code": "x"}).status_code == 404


# --- bezpieczeństwo ---


def test_post_without_custom_header_is_rejected(client):
    del client.headers["X-Learn"]
    assert client.post(f"{LESSON}/run", json={"code": "x = 1\n"}).status_code == 403
    assert client.post(f"{LESSON}/hints/1").status_code == 403
    assert client.post("/api/livecoding/start").status_code == 403


def test_foreign_host_is_rejected(tmp_path):
    app = create_app(db_path=tmp_path / "progress.db")
    assert TestClient(app, base_url="http://evil.example").get("/api/course").status_code == 400


def test_unknown_lesson_and_course_files_are_not_found(client):
    assert client.get("/api/lessons/podstawy/nie-ma-takiej").status_code == 404
    assert client.get("/api/lessons/01-podstawy/01-zmienne").status_code == 404  # ID to slugi bez numerów
    assert client.get("/course/01-podstawy/01-zmienne/solution.py").status_code == 404


def test_code_size_is_limited(client):
    response = client.post(f"{LESSON}/run", json={"code": "#" * (64 * 1024 + 1)})
    assert response.status_code == 422
