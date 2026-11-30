"""API aplikacji + serwowanie frontendu.

Wszystkie trasy to zwykłe ``def`` — FastAPI wykonuje je w puli wątków, więc uruchamianie
pytesta w subprocessie i zapytania do Claude nie blokują serwera.

Lekcje, problemy i zadania od AI to ćwiczenia z tym samym API (treść, wersja robocza, podpowiedzi,
rozwiązanie po zaliczeniu, testy, „Wyjaśnij mój błąd”) pod trzema adresami:
``/api/lessons/{moduł}/{lekcja}``, ``/api/problems/{slug}`` i ``/api/ai/tasks/{id}``.
"""

from __future__ import annotations

import random
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Literal
from urllib.parse import quote

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app import course, generator, updates
from app.db import AiTask, Attempt, ProgressDB, compute_streak, longest_streak
from app.explain import ExplainError, check_key, current_model, explain_failures
from app.runner import run_tests
from app.settings import InvalidKey, KeyStore, key_hint, normalize_key

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_COURSE_DIR = ROOT / "course"
DEFAULT_PROBLEMS_DIR = ROOT / "problems"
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


class GenerateRequest(BaseModel):
    difficulty: Literal["easy", "medium", "hard"]


@dataclass(frozen=True)
class Exercise:
    """Lekcja, problem albo zadanie od AI — wszystko, czego potrzebują wspólne trasy."""

    key: str  # klucz postępu w bazie
    kind: str  # lesson | problem | ai
    title: str
    statement_md: str  # cała treść w Markdownie (dla „Wyjaśnij mój błąd”)
    statement_html: str
    starter: str
    tests: Path | str  # plik test_solution.py albo kod testów (zadania od AI)
    hints: list[str]
    solution: str | None  # nigdy nie trafia do przeglądarki przed zaliczeniem
    section: dict  # okruszek w nagłówku: {"title", "href"}
    next: dict | None = None  # {"title", "href", "label"}
    extra: dict = field(default_factory=dict)  # np. poziom trudności i tematy


LOCKED_SOLUTION = {
    "lesson": "Rozwiązanie wzorcowe odblokuje się po zaliczeniu lekcji.",
    "problem": "Rozwiązanie wzorcowe odblokuje się po rozwiązaniu problemu.",
    "ai": "Rozwiązanie wzorcowe odblokuje się po zaliczeniu zadania.",
}
NO_KNOWN_LESSONS = (
    "Zalicz najpierw co najmniej jedną lekcję — Claude układa zadania wyłącznie z przerobionego materiału."
)


def lesson_href(lesson_id: str) -> str:
    return f"lesson.html?id={quote(lesson_id, safe='')}"


def problem_href(slug: str) -> str:
    return f"lesson.html?problem={quote(slug, safe='')}"


def ai_task_href(task_id: int) -> str:
    return f"lesson.html?ai={task_id}"


def difficulty_info(difficulty: str) -> dict:
    return {"difficulty": difficulty, "difficulty_label": course.DIFFICULTIES.get(difficulty, difficulty)}


def monaco_source() -> str:
    """Lokalna kopia Monaco (praca offline), jeśli istnieje; w przeciwnym razie CDN."""
    return "/vendor/monaco/vs" if (LOCAL_MONACO / "loader.js").is_file() else MONACO_CDN


def local_now() -> datetime:
    return datetime.now().astimezone()


# Ikony modułów idą do <img>, gdzie SVG nie wykona skryptów. CSP blokuje je także wtedy,
# gdy ktoś otworzy adres ikony bezpośrednio.
ICON_HEADERS = {
    "Cache-Control": "no-cache",
    "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'",
    "X-Content-Type-Options": "nosniff",
}


def create_app(
    course_dir: Path = DEFAULT_COURSE_DIR,
    db_path: Path = DEFAULT_DB_PATH,
    today: Callable[[], date] = date.today,
    now: Callable[[], datetime] = local_now,
    explainer: Callable[..., str] = explain_failures,
    key_checker: Callable[[str | None], str] = check_key,
    repo_dir: Path = ROOT,
    problems_dir: Path = DEFAULT_PROBLEMS_DIR,
    task_generator: Callable[..., generator.TaskDraft] = generator.generate_task,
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
                    "icon": f"/api/modules/{module.slug}/icon.svg" if module.icon else None,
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

    @app.get("/api/modules/{module_slug}/icon.svg")
    def get_module_icon(module_slug: str):
        # Ścieżka pliku pochodzi wyłącznie z zeskanowanego kursu, nigdy z adresu żądania.
        module = next((m for m in course.scan_course(course_dir) if m.slug == module_slug), None)
        if module is None or module.icon is None:
            raise HTTPException(404, "Ten moduł nie ma ikony.")
        return Response(module.icon.read_bytes(), media_type="image/svg+xml", headers=ICON_HEADERS)

    # --- ćwiczenia: lekcje, problemy, zadania od AI ---

    def read_solution(path: Path) -> str | None:
        return path.read_text(encoding="utf-8") if path.is_file() else None

    def lesson_exercise(module_slug: str, lesson_slug: str) -> Exercise:
        modules = course.scan_course(course_dir)
        lesson = course.find_lesson(modules, module_slug, lesson_slug)
        if lesson is None:
            raise HTTPException(404, "Nie ma takiej lekcji.")
        module = course.module_of(modules, lesson)
        following = course.next_lesson(modules, lesson)
        return Exercise(
            key=lesson.id,
            kind="lesson",
            title=lesson.title,
            statement_md=(lesson.path / "lesson.md").read_text(encoding="utf-8"),
            statement_html=course.render_theory(lesson),
            starter=course.read_starter(lesson),
            tests=lesson.path / "test_solution.py",
            hints=course.load_hints(lesson),
            solution=read_solution(lesson.path / "solution.py"),
            section={"title": module.title if module else "", "href": f"course.html#{lesson.module_slug}"},
            next={"title": following.title, "href": lesson_href(following.id), "label": "Następna lekcja"}
            if following
            else None,
            extra={"id": lesson.id},
        )

    def problem_exercise(slug: str) -> Exercise:
        problems = course.scan_problems(problems_dir)
        problem = course.find_problem(problems, slug)
        if problem is None:
            raise HTTPException(404, "Nie ma takiego problemu.")
        following = course.next_problem(problems, problem)
        return Exercise(
            key=problem.key,
            kind="problem",
            title=problem.title,
            statement_md=(problem.path / course.PROBLEM_FILE).read_text(encoding="utf-8"),
            statement_html=course.render_problem(problem),
            starter=course.read_starter(problem),
            tests=problem.path / "test_solution.py",
            hints=course.load_hints(problem),
            solution=read_solution(problem.path / "solution.py"),
            section={"title": "Problemy", "href": "problems.html"},
            next={"title": following.title, "href": problem_href(following.slug), "label": "Następny problem"}
            if following
            else None,
            extra={"id": problem.slug, "tags": list(problem.tags), **difficulty_info(problem.difficulty)},
        )

    def ai_exercise(task_id: int) -> Exercise:
        task = db.get_ai_task(task_id)
        if task is None:
            raise HTTPException(404, "Nie ma takiego zadania.")
        return Exercise(
            key=task.key,
            kind="ai",
            title=task.title,
            statement_md=f"# {task.title}\n\n{task.statement}",
            statement_html=course.render_markdown(task.statement),
            starter=task.starter_code,
            tests=task.test_code,
            hints=task.hints,
            solution=task.solution_code,
            section={"title": "Zadania od AI", "href": "ai.html"},
            next={"title": "Nowe zadanie od AI", "href": "ai.html", "label": "Nowe zadanie"},
            extra={"id": task.id, "topics": task.topics, **difficulty_info(task.difficulty)},
        )

    def exercise_routes(base: str, resolve: Callable[..., Exercise]) -> None:
        """Te same trasy dla każdego rodzaju ćwiczenia; `resolve` zamienia adres na ćwiczenie (albo 404)."""

        @app.get(base)
        def get_exercise(exercise: Exercise = Depends(resolve)):
            progress = db.progress(exercise.key)
            return {
                **exercise.extra,
                "kind": exercise.kind,
                "title": exercise.title,
                "section": exercise.section,
                "theory_html": exercise.statement_html,
                "starter_code": exercise.starter,
                "draft_code": db.get_draft(exercise.key),  # autozapis; None = jeszcze nic nie pisano
                "completed": progress.completed,
                "hints_total": len(exercise.hints),
                # Tylko już odkryte — reszta nie opuszcza serwera.
                "hints": rendered_hints(exercise.hints, progress.hints_used),
                "next": exercise.next,
            }

        @app.put(base + "/draft")
        def save_draft(body: CodeRequest, exercise: Exercise = Depends(resolve)):
            db.save_draft(exercise.key, body.code)
            return {"saved": True}

        @app.post(base + "/hints/{number}")
        def reveal_hint(number: int, exercise: Exercise = Depends(resolve)):
            if not 1 <= number <= len(exercise.hints):
                raise HTTPException(404, "Nie ma takiej podpowiedzi.")
            if number > db.progress(exercise.key).hints_used + 1:
                raise HTTPException(409, "Podpowiedzi odkrywa się po kolei.")
            used = db.reveal_hint(exercise.key, number)  # ponowne żądanie o tę samą nic nie zmienia
            return {"hints_total": len(exercise.hints), "hints": rendered_hints(exercise.hints, used)}

        @app.get(base + "/solution")
        def get_solution(exercise: Exercise = Depends(resolve)):
            if not db.progress(exercise.key).completed:
                raise HTTPException(403, LOCKED_SOLUTION[exercise.kind])
            if exercise.solution is None:
                raise HTTPException(404, "To ćwiczenie nie ma rozwiązania wzorcowego.")
            return {"code": exercise.solution}

        @app.post(base + "/run")
        def run(body: CodeRequest, exercise: Exercise = Depends(resolve)):
            if isinstance(exercise.tests, Path) and not exercise.tests.is_file():
                raise HTTPException(500, "Brak pliku test_solution.py.")
            result = run_tests(body.code, exercise.tests)
            db.record_activity(today())  # streak: liczy się każde uruchomienie testów
            newly_completed = result.status == "passed" and db.mark_completed(exercise.key)
            return {
                **result.to_dict(),
                "completed": db.progress(exercise.key).completed,
                "newly_completed": newly_completed,
            }

        @app.post(base + "/explain")
        def explain(body: CodeRequest, exercise: Exercise = Depends(resolve)):
            """„Wyjaśnij mój błąd”: testy uruchamiane od nowa na aktualnym kodzie, potem Claude."""
            result = run_tests(body.code, exercise.tests)
            if result.status == "passed":
                return {"status": "passed", "html": "<p>Wszystkie testy przechodzą — nie ma czego wyjaśniać.</p>"}
            api_key, _source = keys.active()
            try:
                text = explainer(exercise.statement_md, body.code, result, api_key=api_key)
            except ExplainError as exc:
                raise HTTPException(503, str(exc)) from exc
            # Markdown z wyłączonym surowym HTML — odpowiedź modelu nie wstrzyknie kodu na stronę.
            return {"status": result.status, "html": course.render_markdown(text)}

    exercise_routes("/api/lessons/{module_slug}/{lesson_slug}", lesson_exercise)
    exercise_routes("/api/problems/{slug}", problem_exercise)
    exercise_routes("/api/ai/tasks/{task_id}", ai_exercise)

    # --- menu główne: statystyki ---

    def module_done(module: course.Module, completed: set[str]) -> bool:
        return bool(module.lessons) and all(lesson.id in completed for lesson in module.lessons)

    def first_unfinished(modules: list[course.Module], completed: set[str]) -> dict | None:
        for module in modules:
            for lesson in module.lessons:
                if lesson.id not in completed:
                    return {
                        "id": lesson.id,
                        "title": lesson.title,
                        "href": lesson_href(lesson.id),
                        "module_title": module.title,
                        "icon": f"/api/modules/{module.slug}/icon.svg" if module.icon else None,
                    }
        return None

    def recent_completions(
        modules: list[course.Module], problems: list[course.Problem], tasks: list[AiTask], limit: int = 6
    ) -> list[dict]:
        """Ostatnio zaliczone ćwiczenia (pomija te, których już nie ma w kursie)."""
        known = {lesson.id: ("lesson", lesson.title, lesson_href(lesson.id)) for m in modules for lesson in m.lessons}
        known |= {p.key: ("problem", p.title, problem_href(p.slug)) for p in problems}
        known |= {t.key: ("ai", t.title, ai_task_href(t.id)) for t in tasks}
        recent = []
        for key, when in db.completions():
            if key in known:
                kind, title, href = known[key]
                recent.append({"kind": kind, "title": title, "href": href, "completed_at": when.isoformat()})
            if len(recent) == limit:
                break
        return recent

    @app.get("/api/dashboard")
    def get_dashboard():
        modules = course.scan_course(course_dir)
        problems = course.scan_problems(problems_dir)
        tasks = db.list_ai_tasks()
        completed = db.completed_ids()
        activity = db.activity_counts()
        days = set(activity)
        day = today()
        lesson_ids = [lesson.id for module in modules for lesson in module.lessons]
        livecoding = db.livecoding_summary()
        return {
            "today": day.isoformat(),
            "streak": {
                "current": compute_streak(days, day),
                "longest": longest_streak(days),
                "active_today": day in days,
            },
            "activity": {
                "days": {d.isoformat(): runs for d, runs in sorted(activity.items())},
                "active_days": len(days),
                "runs": sum(activity.values()),
            },
            "course": {
                "completed": sum(lesson_id in completed for lesson_id in lesson_ids),
                "total": len(lesson_ids),
                "next": first_unfinished(modules, completed),
                "modules": [
                    {
                        "slug": module.slug,
                        "title": module.title,
                        "icon": f"/api/modules/{module.slug}/icon.svg" if module.icon else None,
                        "completed": sum(lesson.id in completed for lesson in module.lessons),
                        "total": len(module.lessons),
                    }
                    for module in modules
                ],
            },
            "problems": {
                "solved": sum(p.key in completed for p in problems),
                "total": len(problems),
                "by_difficulty": [
                    {
                        "difficulty": key,
                        "label": label,
                        "solved": sum(p.key in completed for p in problems if p.difficulty == key),
                        "total": sum(p.difficulty == key for p in problems),
                    }
                    for key, label in course.DIFFICULTIES.items()
                ],
            },
            "ai": {
                "generated": len(tasks),
                "completed": sum(task.key in completed for task in tasks),
                "known_lessons": sum(lesson_id in completed for lesson_id in lesson_ids),
            },
            "livecoding": {
                "available": bool((m := livecoding_module(modules)) and m.lessons),
                "attempts": livecoding.attempts,
                "passed": livecoding.passed,
                "best_s": livecoding.best_s,
            },
            "recent": recent_completions(modules, problems, tasks),
        }

    # --- Problemy: lista z poziomami trudności ---

    @app.get("/api/problems")
    def list_problems():
        modules = course.scan_course(course_dir)
        problems = course.scan_problems(problems_dir)
        completed = db.completed_ids()
        module_titles = {module.slug: module for module in modules}

        def requirement(slug: str | None) -> dict | None:
            module = module_titles.get(slug) if slug else None
            if module is None:
                return None
            return {"slug": module.slug, "title": module.title, "completed": module_done(module, completed)}

        used_tags = {tag for problem in problems for tag in problem.tags}
        return {
            "difficulties": [{"id": key, "label": label} for key, label in course.DIFFICULTIES.items()],
            "tags": [tag for tag in course.PROBLEM_TAGS if tag in used_tags],
            "problems": [
                {
                    "slug": problem.slug,
                    "number": problem.number,
                    "title": problem.title,
                    "href": problem_href(problem.slug),
                    "tags": list(problem.tags),
                    "requires": requirement(problem.requires),
                    "solved": problem.key in completed,
                    **difficulty_info(problem.difficulty),
                }
                for problem in problems
            ],
        }

    # --- Zadania od AI ---

    @app.get("/api/ai")
    def ai_overview():
        modules = course.scan_course(course_dir)
        completed = db.completed_ids()
        known, _unknown = generator.known_material(modules, completed)
        grouped: dict[str, list[str]] = {}
        for lesson in known:
            grouped.setdefault(lesson.module, []).append(lesson.title)
        _key, source = keys.active()
        return {
            "levels": [{"id": key, "label": level.label, "summary": level.summary} for key, level in generator.LEVELS.items()],
            "known": {
                "lessons": len(known),
                "modules": [{"title": title, "lessons": titles} for title, titles in grouped.items()],
            },
            "key_source": source,
            "model": current_model(),
            "tasks": [
                {
                    "id": task.id,
                    "title": task.title,
                    "href": ai_task_href(task.id),
                    "topics": task.topics,
                    "created_at": task.created_at.isoformat(),
                    "completed": task.key in completed,
                    **difficulty_info(task.difficulty),
                }
                for task in db.list_ai_tasks()
            ],
        }

    @app.post("/api/ai/tasks")
    def create_ai_task(body: GenerateRequest):
        """Claude układa zadanie z przerobionych lekcji; aplikacja sprawdza je testami, zanim je zapisze."""
        known, unknown = generator.known_material(course.scan_course(course_dir), db.completed_ids())
        if not known:
            raise HTTPException(409, NO_KNOWN_LESSONS)
        recent = [task.title for task in db.list_ai_tasks(limit=generator.MAX_RECENT)]
        api_key, _source = keys.active()
        try:
            draft = task_generator(body.difficulty, known, unknown, recent, api_key=api_key)
        except ExplainError as exc:
            raise HTTPException(503, str(exc)) from exc
        task_id = db.add_ai_task(
            difficulty=body.difficulty,
            title=draft.title,
            statement=draft.statement,
            starter_code=draft.starter_code,
            test_code=draft.test_code,
            solution_code=draft.solution_code,
            hints=draft.hints,
            topics=draft.topics,
            model=current_model(),
        )
        return {"id": task_id, "href": ai_task_href(task_id)}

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
