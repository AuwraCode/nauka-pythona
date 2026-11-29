"""API aplikacji + serwowanie frontendu.

Wszystkie trasy to zwykłe ``def`` — FastAPI wykonuje je w puli wątków, więc
uruchamianie pytesta w subprocessie nie blokuje serwera.
"""

from __future__ import annotations

import random
from collections.abc import Callable
from datetime import date, datetime, timedelta
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app import course, updates
from app.db import Attempt, ProgressDB, compute_streak
from app.explain import ExplainError, check_key, current_model, explain_failures
from app.runner import RunResult, run_tests
from app.settings import InvalidKey, KeyStore, key_hint, normalize_key

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_COURSE_DIR = ROOT / "course"
DEFAULT_DB_PATH = ROOT / "data" / "progress.db"
STATIC_DIR = Path(__file__).resolve().parent / "static"

MONACO_VERSION = "0.52.2"  # musi się zgadzać z scripts/vendor_monaco.sh
MONACO_CDN = f"https://cdn.jsdelivr.net/npm/monaco-editor@{MONACO_VERSION}/min/vs"
LOCAL_MONACO = STATIC_DIR / "vendor" / "monaco" / "vs"  # tworzy `make vendor`

LIVECODING_DURATION_S = 30 * 60
LIVECODING_GRACE_S = 15  # zapas na opóźnienia przeglądarki przy testach przykładowych
MAX_CODE_CHARS = 64 * 1024
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]
CSRF_HEADER = "x-learn"


class CodeRequest(BaseModel):
    code: str = Field(max_length=MAX_CODE_CHARS)


class SubmitRequest(CodeRequest):
    time_up: bool = False


class ApiKeyRequest(BaseModel):
    key: str = Field(max_length=1000)


def monaco_source() -> str:
    """Lokalna kopia Monaco (praca offline), jeśli istnieje; w przeciwnym razie CDN."""
    return "/vendor/monaco/vs" if (LOCAL_MONACO / "loader.js").is_file() else MONACO_CDN


def local_now() -> datetime:
    return datetime.now().astimezone()


def create_app(
    course_dir: Path = DEFAULT_COURSE_DIR,
    db_path: Path = DEFAULT_DB_PATH,
    today: Callable[[], date] = date.today,
    now: Callable[[], datetime] = local_now,
    explainer: Callable[..., str] = explain_failures,
    key_checker: Callable[[str | None], str] = check_key,
    repo_dir: Path = ROOT,
) -> FastAPI:
    db = ProgressDB(db_path)
    # Klucz wklejony w Ustawieniach leży obok bazy postępu — w data/, poza repozytorium.
    keys = KeyStore(Path(db_path).parent / "anthropic_api_key")
    app = FastAPI(title="Nauka Pythona", docs_url=None, redoc_url=None, openapi_url=None)

    # Ochrona przed DNS rebinding: obca domena wskazująca na 127.0.0.1 dostanie 400.
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=ALLOWED_HOSTS)

    @app.middleware("http")
    async def require_csrf_header(request: Request, call_next):
        # Serwer wykonuje kod z żądań. Własnego nagłówka nie wyśle żadna obca strona
        # otwarta w przeglądarce (brak CORS), więc nie odpali kodu ani nie zmieni postępu.
        if request.method not in ("GET", "HEAD") and request.headers.get(CSRF_HEADER) != "1":
            return JSONResponse({"detail": "Brak nagłówka X-Learn — żądanie odrzucone."}, 403)
        response = await call_next(request)
        # Frontend zawsze świeży po zmianach (przeglądarka sprawdza ETag, więc to nadal szybkie).
        # Monaco w /vendor/ ma przypiętą wersję, więc może zostać w pamięci podręcznej.
        if not request.url.path.startswith(("/api/", "/vendor/")):
            response.headers.setdefault("Cache-Control", "no-cache")
        return response

    def lesson_or_404(module_slug: str, lesson_slug: str) -> course.Lesson:
        lesson = course.find_lesson(course.scan_course(course_dir), module_slug, lesson_slug)
        if lesson is None:
            raise HTTPException(404, "Nie ma takiej lekcji.")
        return lesson

    def rendered_hints(hints: list[str], revealed: int) -> list[str]:
        return [course.render_markdown(hint) for hint in hints[:revealed]]

    def livecoding_module(modules: list[course.Module]) -> course.Module | None:
        return next((m for m in modules if m.slug == course.LIVECODING_MODULE), None)

    @app.get("/api/config")
    def get_config():
        return {"monaco_vs": monaco_source()}

    # --- lista i lekcje ---

    @app.get("/api/course")
    def get_course():
        modules = course.scan_course(course_dir)
        completed = db.completed_ids()
        lesson_ids = [lesson.id for module in modules for lesson in module.lessons]
        livecoding = livecoding_module(modules)
        return {
            "modules": [
                {
                    "slug": module.slug,
                    "title": module.title,
                    "lessons": [
                        {"id": lesson.id, "title": lesson.title, "completed": lesson.id in completed}
                        for lesson in module.lessons
                    ],
                }
                for module in modules
            ],
            "stats": {
                "completed": sum(lesson_id in completed for lesson_id in lesson_ids),
                "total": len(lesson_ids),
                "streak": compute_streak(db.activity_days(), today()),
            },
            "livecoding_available": bool(livecoding and livecoding.lessons),
        }

    @app.get("/api/lessons/{module_slug}/{lesson_slug}")
    def get_lesson(module_slug: str, lesson_slug: str):
        lesson = lesson_or_404(module_slug, lesson_slug)
        hints = course.load_hints(lesson)
        progress = db.progress(lesson.id)
        modules = course.scan_course(course_dir)
        following = course.next_lesson(modules, lesson)
        module = course.module_of(modules, lesson)
        return {
            "id": lesson.id,
            "title": lesson.title,
            "module_title": module.title if module else "",
            "theory_html": course.render_theory(lesson),
            "starter_code": course.read_starter(lesson),
            "draft_code": db.get_draft(lesson.id),  # autozapis; None = jeszcze nic nie pisano
            "completed": progress.completed,
            "hints_total": len(hints),
            # Tylko już odkryte — reszta nie opuszcza serwera.
            "hints": rendered_hints(hints, progress.hints_used),
            "next_lesson": {"id": following.id, "title": following.title} if following else None,
        }

    @app.put("/api/lessons/{module_slug}/{lesson_slug}/draft")
    def save_draft(module_slug: str, lesson_slug: str, body: CodeRequest):
        lesson = lesson_or_404(module_slug, lesson_slug)
        db.save_draft(lesson.id, body.code)
        return {"saved": True}

    @app.post("/api/lessons/{module_slug}/{lesson_slug}/hints/{number}")
    def reveal_hint(module_slug: str, lesson_slug: str, number: int):
        lesson = lesson_or_404(module_slug, lesson_slug)
        hints = course.load_hints(lesson)
        if not 1 <= number <= len(hints):
            raise HTTPException(404, "Nie ma takiej podpowiedzi.")
        if number > db.progress(lesson.id).hints_used + 1:
            raise HTTPException(409, "Podpowiedzi odkrywa się po kolei.")
        used = db.reveal_hint(lesson.id, number)  # ponowne żądanie o tę samą nic nie zmienia
        return {"hints_total": len(hints), "hints": rendered_hints(hints, used)}

    @app.get("/api/lessons/{module_slug}/{lesson_slug}/solution")
    def get_solution(module_slug: str, lesson_slug: str):
        lesson = lesson_or_404(module_slug, lesson_slug)
        if not db.progress(lesson.id).completed:
            raise HTTPException(403, "Rozwiązanie wzorcowe odblokuje się po zaliczeniu lekcji.")
        path = lesson.path / "solution.py"
        if not path.is_file():
            raise HTTPException(404, "Ta lekcja nie ma rozwiązania wzorcowego.")
        return {"code": path.read_text(encoding="utf-8")}

    @app.post("/api/lessons/{module_slug}/{lesson_slug}/run")
    def run(module_slug: str, lesson_slug: str, body: CodeRequest):
        lesson = lesson_or_404(module_slug, lesson_slug)
        test_file = lesson.path / "test_solution.py"
        if not test_file.is_file():
            raise HTTPException(500, "Lekcja nie ma pliku test_solution.py.")
        result = run_tests(body.code, test_file)
        db.record_activity(today())  # streak: liczy się każde uruchomienie testów
        newly_completed = result.status == "passed" and db.mark_completed(lesson.id)
        return {
            **result.to_dict(),
            "completed": db.progress(lesson.id).completed,
            "newly_completed": newly_completed,
        }

    @app.post("/api/lessons/{module_slug}/{lesson_slug}/explain")
    def explain(module_slug: str, lesson_slug: str, body: CodeRequest):
        """„Wyjaśnij mój błąd”: testy uruchamiane od nowa na aktualnym kodzie, potem Claude."""
        lesson = lesson_or_404(module_slug, lesson_slug)
        result = run_tests(body.code, lesson.path / "test_solution.py")
        if result.status == "passed":
            return {"status": "passed", "html": "<p>Wszystkie testy przechodzą — nie ma czego wyjaśniać.</p>"}
        lesson_markdown = (lesson.path / "lesson.md").read_text(encoding="utf-8")
        api_key, _source = keys.active()
        try:
            text = explainer(lesson_markdown, body.code, result, api_key=api_key)
        except ExplainError as exc:
            raise HTTPException(503, str(exc)) from exc
        # Markdown z wyłączonym surowym HTML — odpowiedź modelu nie wstrzyknie kodu na stronę.
        return {"status": result.status, "html": course.render_markdown(text)}

    # --- Ustawienia: klucz API (pełny klucz nigdy nie wraca do przeglądarki) ---

    def settings_view() -> dict:
        key, source = keys.active()
        return {
            "api_key": {
                "source": source,  # "env" (zmienna środowiskowa), "app" (wklejony tutaj) albo None
                "hint": key_hint(key) if key else None,
                "stored_in_app": keys.stored() is not None,
            },
            "model": current_model(),
        }

    @app.get("/api/settings")
    def get_settings():
        return settings_view()

    @app.put("/api/settings/api-key")
    def save_api_key(body: ApiKeyRequest):
        try:
            keys.save(normalize_key(body.key))
        except InvalidKey as exc:
            raise HTTPException(400, str(exc)) from exc
        return settings_view()

    @app.delete("/api/settings/api-key")
    def delete_api_key():
        keys.delete()
        return settings_view()

    @app.post("/api/settings/api-key/check")
    def check_api_key():
        api_key, source = keys.active()
        if source is None:
            raise HTTPException(400, "Najpierw wklej klucz i zapisz go.")
        try:
            return {"ok": True, "message": key_checker(api_key)}
        except ExplainError as exc:
            raise HTTPException(503, str(exc)) from exc

    # --- Aktualizacje z GitHuba ---

    @app.post("/api/updates/check")
    def updates_check():
        try:
            return updates.check(repo_dir)
        except updates.UpdateError as exc:
            raise HTTPException(503, str(exc)) from exc

    @app.post("/api/updates/apply")
    def updates_apply():
        try:
            return updates.apply(repo_dir)
        except updates.UpdateError as exc:
            raise HTTPException(503, str(exc)) from exc

    # --- Livecoding: próby zapisywane na serwerze ---

    def deadline(attempt: Attempt) -> datetime:
        return attempt.started_at + timedelta(seconds=LIVECODING_DURATION_S)

    def attempt_state(attempt: Attempt) -> str:
        if attempt.finished:
            return "passed" if attempt.passed else "failed"
        if now() <= deadline(attempt) + timedelta(seconds=LIVECODING_GRACE_S):
            return "in_progress"
        return "abandoned"  # strona zamknięta albo odświeżona przed zatwierdzeniem

    def attempt_summary(attempt: Attempt, titles: dict[str, str]) -> dict:
        return {
            "id": attempt.id,
            "lesson_id": attempt.lesson_id,
            "title": titles.get(attempt.lesson_id, attempt.lesson_id),
            "started_at": attempt.started_at.isoformat(),
            "state": attempt_state(attempt),
            "finished": attempt.finished,
            "duration_s": attempt.duration_s,
            "time_up": attempt.time_up,
            "tests_passed": attempt.tests_passed,
            "tests_total": attempt.tests_total,
            "sample_runs": attempt.sample_runs,
        }

    def lesson_titles(modules: list[course.Module]) -> dict[str, str]:
        return {lesson.id: lesson.title for module in modules for lesson in module.lessons}

    def attempt_or_404(attempt_id: int) -> tuple[Attempt, course.Lesson]:
        attempt = db.get_attempt(attempt_id)
        if attempt is None:
            raise HTTPException(404, "Nie ma takiej próby.")
        lesson = course.lesson_by_id(course.scan_course(course_dir), attempt.lesson_id)
        if lesson is None:
            raise HTTPException(404, "Zadanie z tej próby już nie istnieje.")
        return attempt, lesson

    @app.get("/api/livecoding/history")
    def livecoding_history():
        modules = course.scan_course(course_dir)
        module = livecoding_module(modules)
        titles = lesson_titles(modules)
        return {
            "available": bool(module and module.lessons),
            "duration_s": LIVECODING_DURATION_S,
            "attempts": [attempt_summary(attempt, titles) for attempt in db.list_attempts()],
        }

    @app.post("/api/livecoding/start")
    def livecoding_start():
        module = livecoding_module(course.scan_course(course_dir))
        if module is None or not module.lessons:
            raise HTTPException(404, "Moduł 10 (zadania rekrutacyjne) nie ma jeszcze zadań.")
        completed = db.completed_ids()
        pool = [lesson for lesson in module.lessons if lesson.id not in completed] or list(module.lessons)
        lesson = random.choice(pool)
        started_at = now()
        attempt_id = db.start_attempt(lesson.id, started_at)
        # Celowo bez podpowiedzi i bez informacji o rozwiązaniu.
        return {
            "attempt_id": attempt_id,
            "id": lesson.id,
            "title": lesson.title,
            "theory_html": course.render_theory(lesson),
            "starter_code": course.read_starter(lesson),
            "duration_s": LIVECODING_DURATION_S,
            "deadline": (started_at + timedelta(seconds=LIVECODING_DURATION_S)).isoformat(),
            "has_public_tests": course.has_public_tests(lesson),
        }

    @app.post("/api/livecoding/{attempt_id}/run")
    def livecoding_run(attempt_id: int, body: CodeRequest):
        """Testy przykładowe (jawne) w trakcie próby — bez zaliczania czegokolwiek."""
        attempt, lesson = attempt_or_404(attempt_id)
        if attempt.finished:
            raise HTTPException(409, "Ta próba jest już zakończona.")
        if now() > deadline(attempt) + timedelta(seconds=LIVECODING_GRACE_S):
            raise HTTPException(409, "Czas minął — zatwierdź rozwiązanie.")
        if not course.has_public_tests(lesson):
            raise HTTPException(400, "To zadanie nie ma jawnych testów przykładowych.")
        result = run_tests(body.code, lesson.path / "test_solution.py", marker=course.PUBLIC_MARKER)
        db.count_sample_run(attempt.id)
        db.record_activity(today())
        return result.to_dict()

    @app.post("/api/livecoding/{attempt_id}/submit")
    def livecoding_submit(attempt_id: int, body: SubmitRequest):
        """Zatwierdzenie: pełny zestaw testów (także ukryte), zapis wyniku w historii."""
        attempt, lesson = attempt_or_404(attempt_id)
        if attempt.finished:
            raise HTTPException(409, "Ta próba została już zatwierdzona.")
        result = run_tests(body.code, lesson.path / "test_solution.py")
        elapsed = (now() - attempt.started_at).total_seconds()
        passed = result.status == "passed"
        closed = db.finish_attempt(
            attempt.id,
            finished_at=now(),
            duration_s=min(int(elapsed), LIVECODING_DURATION_S),
            time_up=body.time_up or elapsed >= LIVECODING_DURATION_S,
            passed=passed,
            tests_passed=result.passed,
            tests_total=result.total,
        )
        if not closed:  # równoległe zatwierdzenie tej samej próby
            raise HTTPException(409, "Ta próba została już zatwierdzona.")
        db.record_activity(today())
        newly_completed = passed and db.mark_completed(lesson.id)
        titles = lesson_titles(course.scan_course(course_dir))
        return {
            **result.to_dict(),
            "completed": db.progress(lesson.id).completed,
            "newly_completed": newly_completed,
            "attempt": attempt_summary(db.get_attempt(attempt.id), titles),
        }

    # Po trasach API — inaczej montaż na "/" przechwyciłby /api/...
    # Serwowany jest wyłącznie app/static/, nigdy course/ (tam leżą rozwiązania).
    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
    return app
