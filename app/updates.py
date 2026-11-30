"""Aktualizacje z GitHuba (strona Ustawienia): sprawdzenie i pobranie nowych lekcji przez git.

Nowe lekcje i zmiany frontendu działają od razu po odświeżeniu strony (kurs jest czytany przy
każdym żądaniu). Zmiany w kodzie Pythona albo zależnościach wymagają restartu serwera.
Postęp (data/) i klucz API nie są w repozytorium, więc aktualizacja ich nie dotyka.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

RESTART_FILES = {"main.py", "pyproject.toml", "uv.lock"}
GIT_TIMEOUT_S = 60


class UpdateError(Exception):
    """Błąd z komunikatem gotowym do pokazania na stronie."""


def _git(repo: Path, *args: str, timeout: float = GIT_TIMEOUT_S) -> str:
    # GIT_TERMINAL_PROMPT=0: git nie zawiśnie, czekając na hasło, którego nikt nie wpisze.
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C"}
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=repo,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    except FileNotFoundError as exc:
        raise UpdateError("Nie znaleziono programu git — zainstaluj go (instrukcja w README).") from exc
    except subprocess.TimeoutExpired as exc:
        raise UpdateError("Git nie odpowiedział na czas — sprawdź połączenie z internetem.") from exc
    if proc.returncode != 0:
        raise UpdateError((proc.stderr or proc.stdout).strip() or f"git {args[0]} zakończył się błędem")
    return proc.stdout


def _ensure_tracking(repo: Path) -> None:
    try:
        _git(repo, "rev-parse", "--is-inside-work-tree")
    except UpdateError as exc:
        raise UpdateError("Ta kopia aplikacji nie jest repozytorium git — pobierz ją przez git clone (instrukcja w README).") from exc
    try:
        _git(repo, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    except UpdateError as exc:
        raise UpdateError("Ta kopia nie jest połączona z repozytorium na GitHubie — sklonuj je przez git clone.") from exc


def needs_restart(files: list[str]) -> bool:
    return any(path in RESTART_FILES or (path.startswith("app/") and not path.startswith("app/static/")) for path in files)


def _summarize(repo: Path, rev_range: str) -> dict:
    files: list[str] = []
    new_lessons = new_problems = 0
    for line in _git(repo, "diff", "--name-status", rev_range).splitlines():
        parts = line.split("\t")
        status, path = parts[0], parts[-1]
        files.append(path)
        if status.startswith("A") and path.startswith("course/") and path.endswith("/lesson.md"):
            new_lessons += 1
        if status.startswith("A") and path.startswith("problems/") and path.endswith("/problem.md"):
            new_problems += 1
    return {
        "files": files,
        "new_lessons": new_lessons,
        "new_problems": new_problems,
        "needs_restart": needs_restart(files),
    }


def check(repo: Path) -> dict:
    """Pobiera informacje z GitHuba (git fetch) i mówi, co nowego czeka na pobranie."""
    _ensure_tracking(repo)
    try:
        _git(repo, "fetch", "--quiet")
    except UpdateError as exc:
        raise UpdateError(f"Nie udało się połączyć z GitHubem: {exc}") from exc
    behind = int(_git(repo, "rev-list", "--count", "HEAD..@{u}").strip() or 0)
    if not behind:
        return {"behind": 0, "commits": [], "files": [], "new_lessons": 0, "new_problems": 0, "needs_restart": False}
    commits = _git(repo, "log", "--format=%s", "HEAD..@{u}").splitlines()
    return {"behind": behind, "commits": commits[:20], **_summarize(repo, "HEAD..@{u}")}


def apply(repo: Path) -> dict:
    """Pobiera zmiany (git pull --ff-only) — nigdy nie scala ani nie nadpisuje lokalnych zmian."""
    _ensure_tracking(repo)
    before = _git(repo, "rev-parse", "HEAD").strip()
    try:
        _git(repo, "pull", "--ff-only", "--quiet", timeout=120)
    except UpdateError as exc:
        raise UpdateError(f"Nie udało się pobrać zmian: {exc}") from exc
    after = _git(repo, "rev-parse", "HEAD").strip()
    if before == after:
        return {"updated": False, "files": [], "new_lessons": 0, "new_problems": 0, "needs_restart": False}
    return {"updated": True, **_summarize(repo, f"{before}..{after}")}
