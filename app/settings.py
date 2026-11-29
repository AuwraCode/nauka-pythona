"""Klucz Anthropic API wklejony w aplikacji (strona Ustawienia).

Klucz trafia do pliku data/anthropic_api_key — katalog data/ jest w .gitignore, więc nigdy
nie trafi do repozytorium. Na macOS/Linuksie plik ma prawa 600 (czyta go tylko właściciel).
Zmienna środowiskowa ANTHROPIC_API_KEY (np. z .envrc) ma pierwszeństwo przed plikiem.
Pełny klucz nigdy nie wraca do przeglądarki — tylko jego końcówka.
"""

from __future__ import annotations

import os
import re
from pathlib import Path

KEY_RE = re.compile(r"^sk-ant-[A-Za-z0-9_\-]{10,500}$")
ENV_NAME = "ANTHROPIC_API_KEY"


class InvalidKey(ValueError):
    """Wklejony tekst nie wygląda na klucz Anthropic API."""


def normalize_key(raw: str) -> str:
    """Usuwa spacje, znaki nowej linii i cudzysłowy, które łatwo skopiować razem z kluczem."""
    key = raw.strip().strip("\"'").strip()
    if not KEY_RE.match(key):
        raise InvalidKey("To nie wygląda na klucz Anthropic API — powinien zaczynać się od sk-ant- i nie mieć spacji.")
    return key


def key_hint(key: str) -> str:
    return f"sk-ant-…{key[-4:]}"


class KeyStore:
    def __init__(self, path: Path) -> None:
        self.path = Path(path)

    def stored(self) -> str | None:
        try:
            key = self.path.read_text(encoding="utf-8").strip()
        except OSError:
            return None
        return key or None

    def save(self, key: str) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        # Plik od razu tworzony z prawami 600 — bez chwili, w której inni mogliby go przeczytać.
        fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(key)
        if os.name == "posix":
            os.chmod(self.path, 0o600)  # gdy plik istniał wcześniej z innymi prawami

    def delete(self) -> None:
        self.path.unlink(missing_ok=True)

    def active(self) -> tuple[str | None, str | None]:
        """(klucz, źródło): źródło to "env" (zmienna środowiskowa), "app" (Ustawienia) albo None."""
        env_key = os.environ.get(ENV_NAME, "").strip()
        if env_key:
            return env_key, "env"
        stored = self.stored()
        if stored:
            return stored, "app"
        return None, None
