"""„Wyjaśnij mój błąd” — budowa pytania do Claude i endpoint. Żaden test nie łączy się z API."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.explain import ExplainError, build_prompt, explain_failures
from app.runner import run_tests
from app.server import create_app

LESSON_DIR = Path(__file__).resolve().parent.parent / "course" / "01-podstawy" / "01-zmienne"
EXPLAIN = "/api/lessons/podstawy/zmienne/explain"
WRONG = (
    "def gross_price(net, vat_rate):\n"
    "    return round(net * (1 + vat_rate), 2)\n"
    "\n"
    "def format_pln(amount):\n"
    "    return f'{round(amount, 2)} zł'\n"
    "\n"
    "def parse_amount(text):\n"
    "    return float(text.strip().replace(',', '.'))\n"
    "\n"
    "def receipt_line(name, net, vat_rate):\n"
    "    return None\n"
)


def read(name: str) -> str:
    return (LESSON_DIR / name).read_text(encoding="utf-8")


class FakeExplainer:
    """Zapamiętuje, z czym zostało wywołane, i zwraca podany Markdown."""

    def __init__(self, answer: str = "**round** nie dopisuje zer — użyj `:.2f`.", error: str = "") -> None:
        self.answer = answer
        self.error = error
        self.calls = []

    def __call__(self, lesson_markdown, code, result, api_key=None):
        self.calls.append((lesson_markdown, code, result, api_key))
        if self.error:
            raise ExplainError(self.error)
        return self.answer


def make_client(tmp_path: Path, explainer) -> TestClient:
    app = create_app(db_path=tmp_path / "progress.db", explainer=explainer)
    client = TestClient(app, base_url="http://127.0.0.1")
    client.headers["X-Learn"] = "1"
    return client


def test_prompt_has_numbered_code_and_readable_failures():
    result = run_tests(WRONG, LESSON_DIR / "test_solution.py")
    prompt = build_prompt(WRONG, result)
    assert "  5|     return f'{round(amount, 2)} zł'" in prompt
    assert "wywołanie: format_pln(12.5)" in prompt
    assert "oczekiwano: '12.50 zł' (typ str)" in prompt
    assert "otrzymano: '12.5 zł' (typ str)" in prompt
    assert "kolejnych nieudanych testów" in prompt  # lista jest przycięta


def test_explain_sends_lesson_code_and_results_but_never_the_solution(tmp_path):
    explainer = FakeExplainer()
    response = make_client(tmp_path, explainer).post(EXPLAIN, json={"code": WRONG})
    assert response.status_code == 200
    assert response.json() == {
        "status": "failed",
        "html": "<p><strong>round</strong> nie dopisuje zer — użyj <code>:.2f</code>.</p>\n",
    }
    lesson_markdown, code, result, api_key = explainer.calls[0]
    assert api_key is None  # bez klucza w Ustawieniach SDK sam szuka poświadczeń
    assert lesson_markdown == read("lesson.md")
    assert code == WRONG
    solution_lines = [line.strip() for line in read("solution.py").splitlines() if len(line.strip()) > 20]
    sent = lesson_markdown + code + build_prompt(code, result)
    assert not [line for line in solution_lines if line in sent and line not in read("lesson.md") + WRONG]


def test_explain_does_not_call_claude_when_everything_passes(tmp_path):
    explainer = FakeExplainer()
    data = make_client(tmp_path, explainer).post(EXPLAIN, json={"code": read("solution.py")}).json()
    assert data["status"] == "passed"
    assert explainer.calls == []


def test_explain_errors_are_shown_as_readable_messages(tmp_path):
    client = make_client(tmp_path, FakeExplainer(error="Brak klucza Anthropic API."))
    response = client.post(EXPLAIN, json={"code": WRONG})
    assert response.status_code == 503
    assert response.json()["detail"] == "Brak klucza Anthropic API."


def test_html_from_the_model_is_escaped(tmp_path):
    client = make_client(tmp_path, FakeExplainer(answer="<script>alert(1)</script> [x](javascript:alert(1))"))
    html = client.post(EXPLAIN, json={"code": WRONG}).json()["html"]
    assert "<script>" not in html
    assert 'href="javascript:' not in html  # link odrzucony — zostaje zwykłym tekstem


def test_explain_requires_the_custom_header(tmp_path):
    client = make_client(tmp_path, FakeExplainer())
    del client.headers["X-Learn"]
    assert client.post(EXPLAIN, json={"code": WRONG}).status_code == 403


def test_without_credentials_the_message_points_to_settings(tmp_path, monkeypatch):
    # conftest.py usuwa klucze ze środowiska i kieruje SDK na martwy adres; dodatkowo pusty katalog
    # domowy, żeby nie znalazł też profilu `ant auth login`.
    monkeypatch.setenv("HOME", str(tmp_path))
    result = run_tests(WRONG, LESSON_DIR / "test_solution.py")
    with pytest.raises(ExplainError) as error:
        explain_failures(read("lesson.md"), WRONG, result)
    assert "Ustawieniach" in str(error.value) or "połączenia" in str(error.value)


def test_wrong_key_fails_without_reaching_the_real_api():
    # Adres API wskazuje martwy port (conftest.py), więc nawet z kluczem nic nie wychodzi z komputera.
    with pytest.raises(ExplainError) as error:
        explain_failures(read("lesson.md"), WRONG, run_tests(WRONG, LESSON_DIR / "test_solution.py"), api_key="sk-ant-test-0000000000")
    assert "połączenia" in str(error.value)
