"""Postęp nauki w SQLite: zaliczone lekcje, podpowiedzi, wersje robocze kodu,
dni aktywności (streak) i historia prób Livecodingu."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS lesson_progress (
    lesson_id    TEXT PRIMARY KEY,           -- np. 'podstawy/zmienne'
    hints_used   INTEGER NOT NULL DEFAULT 0,
    completed_at TEXT                        -- ISO 8601 (czas lokalny), NULL = niezaliczona
);
CREATE TABLE IF NOT EXISTS activity_days (
    day TEXT PRIMARY KEY                     -- 'YYYY-MM-DD' (czas lokalny)
);
CREATE TABLE IF NOT EXISTS lesson_drafts (
    lesson_id  TEXT PRIMARY KEY,
    code       TEXT NOT NULL,                -- ostatnia autozapisana wersja z edytora
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS livecoding_attempts (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    lesson_id    TEXT NOT NULL,
    started_at   TEXT NOT NULL,              -- ISO 8601 ze strefą czasową
    finished_at  TEXT,                       -- NULL = w trakcie albo przerwana
    duration_s   INTEGER,                    -- czas od startu do zatwierdzenia (max limit)
    time_up      INTEGER NOT NULL DEFAULT 0, -- 1 = zatwierdzone po upływie czasu
    passed       INTEGER NOT NULL DEFAULT 0, -- 1 = wszystkie testy (także ukryte) zielone
    tests_passed INTEGER NOT NULL DEFAULT 0,
    tests_total  INTEGER NOT NULL DEFAULT 0,
    sample_runs  INTEGER NOT NULL DEFAULT 0  -- ile razy uruchomiono testy przykładowe
);
"""

ATTEMPT_COLUMNS = (
    "id, lesson_id, started_at, finished_at, duration_s, time_up, passed, tests_passed, tests_total, sample_runs"
)


@dataclass(frozen=True)
class Progress:
    hints_used: int = 0
    completed: bool = False


@dataclass(frozen=True)
class Attempt:
    id: int
    lesson_id: str
    started_at: datetime
    finished_at: datetime | None
    duration_s: int | None
    time_up: bool
    passed: bool
    tests_passed: int
    tests_total: int
    sample_runs: int

    @property
    def finished(self) -> bool:
        return self.finished_at is not None

    @classmethod
    def from_row(cls, row: tuple) -> Attempt:
        return cls(
            id=row[0],
            lesson_id=row[1],
            started_at=datetime.fromisoformat(row[2]),
            finished_at=datetime.fromisoformat(row[3]) if row[3] else None,
            duration_s=row[4],
            time_up=bool(row[5]),
            passed=bool(row[6]),
            tests_passed=row[7],
            tests_total=row[8],
            sample_runs=row[9],
        )


class ProgressDB:
    def __init__(self, path: Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        # Połączenie na operację: bezpieczne wątkowo i zawsze zamykane
        # (`with sqlite3.connect()` samo z siebie tylko commituje, nie zamyka).
        conn = sqlite3.connect(self.path, timeout=5)
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def progress(self, lesson_id: str) -> Progress:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT hints_used, completed_at FROM lesson_progress WHERE lesson_id = ?",
                (lesson_id,),
            ).fetchone()
        if row is None:
            return Progress()
        return Progress(hints_used=row[0], completed=row[1] is not None)

    def completed_ids(self) -> set[str]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT lesson_id FROM lesson_progress WHERE completed_at IS NOT NULL"
            ).fetchall()
        return {row[0] for row in rows}

    def reveal_hint(self, lesson_id: str, number: int) -> int:
        """Ustawia liczbę odkrytych podpowiedzi na co najmniej ``number``; zwraca nową wartość."""
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO lesson_progress (lesson_id, hints_used) VALUES (?, ?)
                ON CONFLICT (lesson_id)
                DO UPDATE SET hints_used = MAX(hints_used, excluded.hints_used)
                """,
                (lesson_id, number),
            )
            row = conn.execute(
                "SELECT hints_used FROM lesson_progress WHERE lesson_id = ?", (lesson_id,)
            ).fetchone()
        return row[0]

    def mark_completed(self, lesson_id: str) -> bool:
        """Zalicza lekcję (na stałe). Zwraca True, jeśli to pierwsze zaliczenie."""
        now = datetime.now().isoformat(timespec="seconds")
        with self._connect() as conn:
            before = conn.execute(
                "SELECT completed_at FROM lesson_progress WHERE lesson_id = ?", (lesson_id,)
            ).fetchone()
            conn.execute(
                """
                INSERT INTO lesson_progress (lesson_id, completed_at) VALUES (?, ?)
                ON CONFLICT (lesson_id)
                DO UPDATE SET completed_at = COALESCE(completed_at, excluded.completed_at)
                """,
                (lesson_id, now),
            )
        return before is None or before[0] is None

    def record_activity(self, day: date) -> None:
        with self._connect() as conn:
            conn.execute("INSERT OR IGNORE INTO activity_days (day) VALUES (?)", (day.isoformat(),))

    def activity_days(self) -> set[date]:
        with self._connect() as conn:
            rows = conn.execute("SELECT day FROM activity_days").fetchall()
        return {date.fromisoformat(row[0]) for row in rows}

    # --- wersje robocze kodu (autozapis) ---

    def get_draft(self, lesson_id: str) -> str | None:
        with self._connect() as conn:
            row = conn.execute("SELECT code FROM lesson_drafts WHERE lesson_id = ?", (lesson_id,)).fetchone()
        return row[0] if row else None

    def save_draft(self, lesson_id: str, code: str) -> None:
        now = datetime.now().isoformat(timespec="seconds")
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO lesson_drafts (lesson_id, code, updated_at) VALUES (?, ?, ?)
                ON CONFLICT (lesson_id) DO UPDATE SET code = excluded.code, updated_at = excluded.updated_at
                """,
                (lesson_id, code, now),
            )

    # --- próby Livecodingu ---

    def start_attempt(self, lesson_id: str, started_at: datetime) -> int:
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO livecoding_attempts (lesson_id, started_at) VALUES (?, ?)",
                (lesson_id, started_at.isoformat(timespec="seconds")),
            )
            return cursor.lastrowid

    def get_attempt(self, attempt_id: int) -> Attempt | None:
        with self._connect() as conn:
            row = conn.execute(
                f"SELECT {ATTEMPT_COLUMNS} FROM livecoding_attempts WHERE id = ?", (attempt_id,)
            ).fetchone()
        return Attempt.from_row(row) if row else None

    def list_attempts(self, limit: int = 20) -> list[Attempt]:
        with self._connect() as conn:
            rows = conn.execute(
                f"SELECT {ATTEMPT_COLUMNS} FROM livecoding_attempts ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [Attempt.from_row(row) for row in rows]

    def count_sample_run(self, attempt_id: int) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE livecoding_attempts SET sample_runs = sample_runs + 1 WHERE id = ?", (attempt_id,)
            )

    def finish_attempt(
        self,
        attempt_id: int,
        *,
        finished_at: datetime,
        duration_s: int,
        time_up: bool,
        passed: bool,
        tests_passed: int,
        tests_total: int,
    ) -> bool:
        """Zamyka próbę. Zwraca False, jeśli była już zamknięta (np. podwójne zatwierdzenie)."""
        with self._connect() as conn:
            cursor = conn.execute(
                """
                UPDATE livecoding_attempts
                SET finished_at = ?, duration_s = ?, time_up = ?, passed = ?, tests_passed = ?, tests_total = ?
                WHERE id = ? AND finished_at IS NULL
                """,
                (
                    finished_at.isoformat(timespec="seconds"),
                    duration_s,
                    int(time_up),
                    int(passed),
                    tests_passed,
                    tests_total,
                    attempt_id,
                ),
            )
            return cursor.rowcount == 1


def compute_streak(days: set[date], today: date) -> int:
    """Liczba kolejnych dni aktywności kończących się dziś.

    Jeśli dziś jeszcze nie było aktywności, liczymy od wczoraj — streak nie gaśnie
    w trakcie dnia, tylko gdy cały dzień minie bez nauki.
    """
    day = today if today in days else today - timedelta(days=1)
    streak = 0
    while day in days:
        streak += 1
        day -= timedelta(days=1)
    return streak
