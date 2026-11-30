"""Menu główne (/api/dashboard) i baza: licznik uruchomień, migracja starych baz."""

import sqlite3
from datetime import date
from pathlib import Path

from fastapi.testclient import TestClient

from app.db import ProgressDB
from app.server import create_app

ROOT = Path(__file__).resolve().parent.parent
LESSON_DIR = ROOT / "course" / "01-podstawy" / "01-zmienne"
LESSON = "/api/lessons/podstawy/zmienne"


def make_client(db_path: Path, today: date, problems_dir: Path | None = None) -> TestClient:
    extra = {"problems_dir": problems_dir} if problems_dir else {}
    app = create_app(db_path=db_path, today=lambda: today, **extra)
    client = TestClient(app, base_url="http://127.0.0.1")
    client.headers["X-Learn"] = "1"
    return client


def test_dashboard_for_a_fresh_start(tmp_path):
    data = make_client(tmp_path / "progress.db", date(2026, 11, 30), tmp_path / "brak").get("/api/dashboard").json()
    assert data["today"] == "2026-11-30"
    assert data["streak"] == {"current": 0, "longest": 0, "active_today": False}
    assert data["activity"] == {"days": {}, "active_days": 0, "runs": 0}
    assert data["course"]["completed"] == 0
    assert data["course"]["next"] == {
        "id": "podstawy/zmienne",
        "title": "Zmienne, typy i konwersje",
        "href": "lesson.html?id=podstawy%2Fzmienne",
        "module_title": "01 — Podstawy",
        "icon": "/api/modules/podstawy/icon.svg",
    }
    first = data["course"]["modules"][0]
    assert (first["slug"], first["completed"], first["total"]) == ("podstawy", 0, 6)
    assert data["problems"] == {
        "solved": 0,
        "total": 0,
        "by_difficulty": [
            {"difficulty": "easy", "label": "Łatwe", "solved": 0, "total": 0},
            {"difficulty": "medium", "label": "Średnie", "solved": 0, "total": 0},
            {"difficulty": "hard", "label": "Trudne", "solved": 0, "total": 0},
        ],
    }
    assert data["ai"] == {"generated": 0, "completed": 0, "known_lessons": 0}
    assert data["livecoding"] == {"available": True, "attempts": 0, "passed": 0, "best_s": None}
    assert data["recent"] == []


def test_dashboard_counts_runs_streak_and_recent_completions(tmp_path):
    db = tmp_path / "progress.db"
    solution = (LESSON_DIR / "solution.py").read_text(encoding="utf-8")
    make_client(db, date(2026, 11, 28)).post(f"{LESSON}/run", json={"code": "x = 1\n"})
    for _ in range(2):
        make_client(db, date(2026, 11, 29)).post(f"{LESSON}/run", json={"code": solution})

    data = make_client(db, date(2026, 11, 30)).get("/api/dashboard").json()
    assert data["streak"] == {"current": 2, "longest": 2, "active_today": False}
    assert data["activity"] == {"days": {"2026-11-28": 1, "2026-11-29": 2}, "active_days": 2, "runs": 3}
    assert data["course"]["completed"] == 1
    assert data["course"]["next"]["id"] == "podstawy/operatory"
    assert data["ai"]["known_lessons"] == 1
    [recent] = data["recent"]
    assert (recent["kind"], recent["title"], recent["href"]) == ("lesson", "Zmienne, typy i konwersje", "lesson.html?id=podstawy%2Fzmienne")


def test_database_from_an_older_version_is_migrated(tmp_path):
    path = tmp_path / "progress.db"
    with sqlite3.connect(path) as conn:  # schemat sprzed licznika uruchomień
        conn.execute("CREATE TABLE activity_days (day TEXT PRIMARY KEY)")
        conn.execute("INSERT INTO activity_days VALUES ('2026-11-01')")
    db = ProgressDB(path)
    db.record_activity(date(2026, 11, 2))
    db.record_activity(date(2026, 11, 2))
    assert db.activity_counts() == {date(2026, 11, 1): 0, date(2026, 11, 2): 2}
    assert db.activity_days() == {date(2026, 11, 1), date(2026, 11, 2)}
    ProgressDB(path)  # ponowne otwarcie nie próbuje dodać kolumny drugi raz


def test_new_pages_are_served(tmp_path):
    client = make_client(tmp_path / "progress.db", date(2026, 11, 30))
    for page in ("/", "/course.html", "/problems.html", "/ai.html", "/lesson.html"):
        response = client.get(page)
        assert response.status_code == 200, page
        assert response.headers["cache-control"] == "no-cache"
