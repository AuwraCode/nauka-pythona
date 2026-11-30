"""Zakładka „Problemy”: lista z poziomami trudności i przebieg rozwiązywania (tymczasowe problemy i baza)."""

import shutil
from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.server import create_app

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "problems" / "01-schody"
BASE = "/api/problems/schody"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def make_problems(tmp_path: Path) -> Path:
    """Dwa poprawne problemy (kopie „Schodów”) i jeden z błędnym meta.toml, który ma zostać pominięty."""
    root = tmp_path / "problems"
    for folder, difficulty, requires in (("01-schody", "easy", "podstawy"), ("02-drugi", "hard", "struktury-danych")):
        shutil.copytree(TEMPLATE, root / folder)
        (root / folder / "meta.toml").write_text(
            f'difficulty = "{difficulty}"\ntags = ["matematyka"]\nrequires = "{requires}"\n', encoding="utf-8"
        )
    (root / "02-drugi" / "problem.md").write_text(
        read(TEMPLATE / "problem.md").replace("# Schody", "# Drugi problem", 1), encoding="utf-8"
    )
    broken = root / "03-zly"
    broken.mkdir()
    (broken / "problem.md").write_text("# Zły\n", encoding="utf-8")
    (broken / "meta.toml").write_text('difficulty = "bardzo trudne"\n', encoding="utf-8")
    return root


@pytest.fixture
def client(tmp_path: Path) -> TestClient:
    app = create_app(db_path=tmp_path / "progress.db", problems_dir=make_problems(tmp_path), today=lambda: date(2026, 11, 30))
    client = TestClient(app, base_url="http://127.0.0.1")
    client.headers["X-Learn"] = "1"
    return client


def all_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from all_strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from all_strings(item)


def test_problem_list_has_levels_tags_and_requirements(client):
    data = client.get("/api/problems").json()
    assert [problem["slug"] for problem in data["problems"]] == ["schody", "drugi"]  # 03-zly pominięty
    assert data["problems"][0] == {
        "slug": "schody",
        "number": 1,
        "title": "Schody",
        "href": "lesson.html?problem=schody",
        "tags": ["matematyka"],
        "requires": {"slug": "podstawy", "title": "01 — Podstawy", "completed": False},
        "solved": False,
        "difficulty": "easy",
        "difficulty_label": "Łatwe",
    }
    assert data["problems"][1]["difficulty_label"] == "Trudne"
    assert data["difficulties"] == [
        {"id": "easy", "label": "Łatwe"},
        {"id": "medium", "label": "Średnie"},
        {"id": "hard", "label": "Trudne"},
    ]
    assert data["tags"] == ["matematyka"]


def test_solving_a_problem(client):
    starter, solution = read(TEMPLATE / "starter.py"), read(TEMPLATE / "solution.py")
    problem = client.get(BASE).json()
    assert (problem["kind"], problem["title"], problem["difficulty"]) == ("problem", "Schody", "easy")
    assert problem["section"] == {"title": "Problemy", "href": "problems.html"}
    assert problem["next"] == {"title": "Drugi problem", "href": "lesson.html?problem=drugi", "label": "Następny problem"}
    assert problem["starter_code"] == starter
    assert "Przykłady" in problem["theory_html"] and "<h1>" not in problem["theory_html"]

    result = client.post(f"{BASE}/run", json={"code": starter}).json()
    assert (result["status"], result["completed"]) == ("failed", False)
    assert client.get(f"{BASE}/solution").status_code == 403

    result = client.post(f"{BASE}/run", json={"code": solution}).json()
    assert (result["status"], result["completed"], result["newly_completed"]) == ("passed", True, True)
    assert client.get(f"{BASE}/solution").json() == {"code": solution}
    assert client.get("/api/problems").json()["problems"][0]["solved"] is True
    # Problem to nie lekcja — licznik kursu stoi w miejscu.
    assert client.get("/api/course").json()["stats"]["completed"] == 0


def test_problem_hints_drafts_and_secrets(client):
    solution = read(TEMPLATE / "solution.py")
    secret = [line.strip() for line in solution.splitlines() if "previous + current" in line]
    assert secret
    assert client.post(f"{BASE}/hints/2").status_code == 409
    assert len(client.post(f"{BASE}/hints/1").json()["hints"]) == 1
    client.put(f"{BASE}/draft", json={"code": "# mój szkic\n"})
    data = client.get(BASE).json()
    assert data["draft_code"] == "# mój szkic\n"
    assert (len(data["hints"]), data["hints_total"]) == (1, 3)
    for response in (data, client.post(f"{BASE}/run", json={"code": "x = 1\n"}).json()):
        assert not any(line in text for line in secret for text in all_strings(response))


def test_unknown_and_broken_problems_are_not_found(client):
    assert client.get("/api/problems/nie-ma").status_code == 404
    assert client.get("/api/problems/zly").status_code == 404  # błędny meta.toml
    assert client.post("/api/problems/nie-ma/run", json={"code": "x"}).status_code == 404
    assert client.get("/problems/01-schody/solution.py").status_code == 404  # folder problemów nie jest serwowany


def test_missing_problems_folder_gives_an_empty_list(tmp_path):
    app = create_app(db_path=tmp_path / "progress.db", problems_dir=tmp_path / "brak")
    client = TestClient(app, base_url="http://127.0.0.1")
    assert client.get("/api/problems").json()["problems"] == []
