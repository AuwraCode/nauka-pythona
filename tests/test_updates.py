"""Aktualizacje z GitHuba — na prawdziwym gicie w katalogu tymczasowym (bez sieci)."""

import os
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import updates
from app.server import create_app

# Własna tożsamość commitów — testy nie korzystają z prawdziwego git config.
GIT_ENV = {
    **os.environ,
    "GIT_AUTHOR_NAME": "Test",
    "GIT_AUTHOR_EMAIL": "test@example.com",
    "GIT_COMMITTER_NAME": "Test",
    "GIT_COMMITTER_EMAIL": "test@example.com",
}


def git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, env=GIT_ENV, check=True, capture_output=True)


def commit_file(repo: Path, path: str, content: str, message: str) -> None:
    target = repo / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    git(repo, "add", path)
    git(repo, "commit", "-m", message)
    git(repo, "push", "--quiet", "origin", "main")


@pytest.fixture
def repos(tmp_path: Path) -> tuple[Path, Path]:
    """Repozytorium „na GitHubie” (bare), kopia autora i kopia kolegi."""
    origin = tmp_path / "origin.git"
    git(tmp_path, "init", "--quiet", "--bare", "-b", "main", str(origin))
    author = tmp_path / "author"
    git(tmp_path, "init", "--quiet", "-b", "main", str(author))
    git(author, "remote", "add", "origin", str(origin))
    commit_file(author, "course/01-podstawy/01-zmienne/lesson.md", "# Zmienne\n", "Pierwsza lekcja")
    friend = tmp_path / "friend"
    git(tmp_path, "clone", "--quiet", str(origin), str(friend))
    return author, friend


def test_up_to_date(repos):
    _author, friend = repos
    assert updates.check(friend) == {
        "behind": 0,
        "commits": [],
        "files": [],
        "new_lessons": 0,
        "new_problems": 0,
        "needs_restart": False,
    }


def test_new_lesson_is_detected_and_pulled_without_restart(repos):
    author, friend = repos
    commit_file(author, "course/02-struktury-danych/01-listy/lesson.md", "# Listy\n", "Nowa lekcja: listy")

    data = updates.check(friend)
    assert (data["behind"], data["new_lessons"], data["needs_restart"]) == (1, 1, False)
    assert data["commits"] == ["Nowa lekcja: listy"]

    applied = updates.apply(friend)
    assert (applied["updated"], applied["new_lessons"], applied["needs_restart"]) == (True, 1, False)
    assert (friend / "course/02-struktury-danych/01-listy/lesson.md").is_file()
    assert updates.check(friend)["behind"] == 0
    assert updates.apply(friend)["updated"] is False  # drugi raz nie ma czego pobierać


def test_new_problems_are_counted(repos):
    author, friend = repos
    commit_file(author, "problems/01-schody/problem.md", "# Schody\n", "Nowy problem")
    commit_file(author, "problems/01-schody/solution.py", "x = 1\n", "Rozwiązanie")
    data = updates.check(friend)
    assert (data["behind"], data["new_lessons"], data["new_problems"], data["needs_restart"]) == (2, 0, 1, False)


@pytest.mark.parametrize(
    ("path", "restart"),
    [("app/server.py", True), ("main.py", True), ("uv.lock", True), ("app/static/style.css", False), ("README.md", False)],
)
def test_restart_is_needed_only_for_python_and_dependencies(repos, path, restart):
    author, friend = repos
    commit_file(author, path, "zmiana\n", f"Zmiana {path}")
    assert updates.check(friend)["needs_restart"] is restart


def test_plain_folder_is_not_a_repository(tmp_path):
    with pytest.raises(updates.UpdateError) as error:
        updates.check(tmp_path)
    assert "git clone" in str(error.value)


def test_endpoints(repos, tmp_path):
    author, friend = repos
    client = TestClient(
        create_app(db_path=tmp_path / "progress.db", repo_dir=friend),
        base_url="http://127.0.0.1",
        headers={"X-Learn": "1"},
    )
    commit_file(author, "course/02-struktury-danych/01-listy/lesson.md", "# Listy\n", "Nowa lekcja")
    assert client.post("/api/updates/check").json()["behind"] == 1
    assert client.post("/api/updates/apply").json()["updated"] is True
    del client.headers["X-Learn"]
    assert client.post("/api/updates/apply").status_code == 403


def test_endpoint_reports_missing_repository(tmp_path):
    client = TestClient(
        create_app(db_path=tmp_path / "data" / "progress.db", repo_dir=tmp_path),
        base_url="http://127.0.0.1",
        headers={"X-Learn": "1"},
    )
    response = client.post("/api/updates/check")
    assert response.status_code == 503
    assert "git clone" in response.json()["detail"]
