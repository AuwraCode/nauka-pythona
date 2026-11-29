"""Klucz API wklejony w Ustawieniach: zapis, maskowanie, pierwszeństwo zmiennej środowiskowej."""

import os
import stat
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.explain import ExplainError
from app.server import create_app

KEY = "sk-ant-api03-" + "x" * 80 + "AbCd"
ENV_KEY = "sk-ant-api03-" + "e" * 80 + "WXYZ"
WRONG = "def gross_price(net, vat_rate):\n    return 0\n"


class Recorder:
    """Podstawiony explainer / key_checker — zapamiętuje klucz, z którym go wywołano."""

    def __init__(self, error: str = "") -> None:
        self.keys = []
        self.error = error

    def explain(self, lesson_markdown, code, result, api_key=None):
        self.keys.append(api_key)
        return "ok"

    def check(self, api_key):
        self.keys.append(api_key)
        if self.error:
            raise ExplainError(self.error)
        return "Klucz działa."


@pytest.fixture
def recorder() -> Recorder:
    return Recorder()


@pytest.fixture
def client(tmp_path: Path, recorder: Recorder) -> TestClient:
    app = create_app(db_path=tmp_path / "progress.db", explainer=recorder.explain, key_checker=recorder.check)
    client = TestClient(app, base_url="http://127.0.0.1")
    client.headers["X-Learn"] = "1"
    return client


def test_no_key_by_default(client):
    assert client.get("/api/settings").json()["api_key"] == {"source": None, "hint": None, "stored_in_app": False}


def test_saved_key_is_masked_and_readable_only_by_owner(client, tmp_path):
    response = client.put("/api/settings/api-key", json={"key": KEY})
    assert response.status_code == 200
    assert response.json()["api_key"] == {"source": "app", "hint": "sk-ant-…AbCd", "stored_in_app": True}
    assert KEY not in response.text  # pełny klucz nigdy nie wraca do przeglądarki
    key_file = tmp_path / "anthropic_api_key"
    assert key_file.read_text(encoding="utf-8") == KEY
    if os.name == "posix":
        assert stat.S_IMODE(key_file.stat().st_mode) == 0o600


def test_pasted_whitespace_and_quotes_are_removed(client, tmp_path):
    client.put("/api/settings/api-key", json={"key": f'  "{KEY}"\n'})
    assert (tmp_path / "anthropic_api_key").read_text(encoding="utf-8") == KEY


@pytest.mark.parametrize("bad", ["", "hello", "sk-ant-", "sk-ant-abc def ghi jkl mno", "sk-proj-1234567890abcdef"])
def test_invalid_keys_are_rejected(client, tmp_path, bad):
    response = client.put("/api/settings/api-key", json={"key": bad})
    assert response.status_code == 400
    assert "sk-ant-" in response.json()["detail"]
    assert not (tmp_path / "anthropic_api_key").exists()


def test_environment_variable_takes_precedence(client, monkeypatch):
    client.put("/api/settings/api-key", json={"key": KEY})
    monkeypatch.setenv("ANTHROPIC_API_KEY", ENV_KEY)
    assert client.get("/api/settings").json()["api_key"] == {"source": "env", "hint": "sk-ant-…WXYZ", "stored_in_app": True}


def test_delete_removes_stored_key(client, tmp_path):
    client.put("/api/settings/api-key", json={"key": KEY})
    data = client.delete("/api/settings/api-key").json()
    assert data["api_key"] == {"source": None, "hint": None, "stored_in_app": False}
    assert not (tmp_path / "anthropic_api_key").exists()


def test_check_key(client, recorder):
    assert client.post("/api/settings/api-key/check").status_code == 400  # brak klucza
    client.put("/api/settings/api-key", json={"key": KEY})
    assert client.post("/api/settings/api-key/check").json() == {"ok": True, "message": "Klucz działa."}
    assert recorder.keys == [KEY]


def test_check_key_reports_errors(tmp_path):
    recorder = Recorder(error="Klucz Anthropic API jest nieprawidłowy.")
    app = create_app(db_path=tmp_path / "progress.db", key_checker=recorder.check)
    client = TestClient(app, base_url="http://127.0.0.1", headers={"X-Learn": "1"})
    client.put("/api/settings/api-key", json={"key": KEY})
    response = client.post("/api/settings/api-key/check")
    assert response.status_code == 503
    assert response.json()["detail"] == "Klucz Anthropic API jest nieprawidłowy."


def test_explain_uses_the_key_from_settings(client, recorder):
    client.put("/api/settings/api-key", json={"key": KEY})
    assert client.post("/api/lessons/podstawy/zmienne/explain", json={"code": WRONG}).status_code == 200
    assert recorder.keys == [KEY]


def test_key_never_appears_in_other_responses(client):
    client.put("/api/settings/api-key", json={"key": KEY})
    for path in ("/api/settings", "/api/course", "/api/lessons/podstawy/zmienne", "/api/config"):
        assert KEY not in client.get(path).text, path


def test_settings_changes_require_the_custom_header(client):
    del client.headers["X-Learn"]
    assert client.put("/api/settings/api-key", json={"key": KEY}).status_code == 403
    assert client.delete("/api/settings/api-key").status_code == 403
    assert client.post("/api/settings/api-key/check").status_code == 403
