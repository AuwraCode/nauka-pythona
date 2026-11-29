"""Wspólne ustawienia testów aplikacji."""

import pytest


@pytest.fixture(autouse=True)
def no_real_anthropic_api(monkeypatch):
    # Prawdziwy klucz może być w środowisku (np. z .envrc) — testy nigdy go nie używają
    # i nigdy nie łączą się z API: adres API wskazuje port, na którym nic nie nasłuchuje.
    for name in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_PROFILE", "LEARN_AI_MODEL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "http://127.0.0.1:9")
