"""Start aplikacji: `uv run main.py` albo `make run`.

Zmienne środowiskowe (opcjonalne):
  LEARN_PORT — port serwera (domyślnie 8765)
  LEARN_DB   — ścieżka do bazy SQLite z postępem (domyślnie data/progress.db)
"""

import os
import sys
from pathlib import Path

import uvicorn

from app.server import DEFAULT_DB_PATH, create_app, monaco_source


def main() -> None:
    # Konsola Windowsa nie zawsze ma UTF-8 — polskie znaki nie mogą wywrócić startu.
    sys.stdout.reconfigure(errors="replace")
    port = int(os.environ.get("LEARN_PORT", "8765"))
    db_path = Path(os.environ.get("LEARN_DB", DEFAULT_DB_PATH))
    app = create_app(db_path=db_path)
    editor = (
        "lokalna kopia (działa bez internetu)"
        if monaco_source().startswith("/")
        else "z CDN (potrzebny internet; kopię offline daje `make vendor` na macOS/Linuksie)"
    )
    print(f"\n  Nauka Pythona → http://127.0.0.1:{port}\n  Edytor Monaco: {editor}\n")
    # Tylko 127.0.0.1: serwer wykonuje kod, nie może być widoczny w sieci.
    uvicorn.run(app, host="127.0.0.1", port=port)


if __name__ == "__main__":
    main()
