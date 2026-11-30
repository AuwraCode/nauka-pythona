"""Zasady treści wspólne dla walidatora (`make check`) i zadań układanych przez Claude.

Pilnują rzeczy, których nie widać w samych testach: zwrotów do ucznia bez form rodzajowych,
przykładów kodu mieszczących się w kolumnie teorii i komunikatów asercji, z których aplikacja
buduje widok „Oczekiwano / Otrzymano”.
"""

from __future__ import annotations

import ast
import re
import textwrap

# „zrobiłeś”, „zrobiłaś”, „zrobiłbyś”, „zrobiłabyś” — zwracamy się do ucznia bez rodzaju.
GENDERED_RE = re.compile(r"\b\w+(?:łeś|łaś|łbyś|łabyś)\b", re.IGNORECASE)
# Blok kodu w Markdownie, także wcięty (np. w liście numerowanej): (wcięcie, język, treść).
CODE_BLOCK_RE = re.compile(r"^([ \t]*)```(\w*)\n(.*?)^\1```", re.DOTALL | re.MULTILINE)
# Tyle znaków mieści się w bloku kodu w kolumnie teorii bez przewijania w bok
# (to też limit PEP 8 dla komentarzy i docstringów).
MAX_CODE_LINE = 72
CALL_MESSAGE = "powinno zwrócić"  # komunikat asercji: f"{wywołanie} powinno zwrócić {expected!r}, …"


def gendered_forms(text: str) -> list[str]:
    return [match.group(0) for match in GENDERED_RE.finditer(text)]


def code_blocks(markdown: str) -> list[tuple[str, str]]:
    """(język, treść bez wcięcia z Markdownu) dla każdego bloku ```."""
    return [(lang, textwrap.dedent(body)) for _indent, lang, body in CODE_BLOCK_RE.findall(markdown)]


def long_code_lines(markdown: str, limit: int = MAX_CODE_LINE) -> list[str]:
    """Linie bloków kodu dłuższe niż ``limit`` znaków."""
    return [line for _lang, body in code_blocks(markdown) for line in body.splitlines() if len(line) > limit]


def section(markdown: str, heading: str) -> str | None:
    """Treść sekcji ``## heading`` (do następnego nagłówka ``## ``) albo None."""
    marker = f"## {heading}"
    if marker not in markdown:
        return None
    return markdown.split(marker, 1)[1].split("\n## ", 1)[0]


def mistake_pairs(markdown: str) -> int | None:
    """Liczba par ❌ / ✅ w sekcji „Typowe błędy” albo None, gdy sekcji nie ma."""
    text = section(markdown, "Typowe błędy")
    if text is None:
        return None
    return min(text.count("❌"), text.count("✅"))


def assertion_issues(test_source: str) -> list[str]:
    """Asercje bez komunikatu i brak konwencji „… powinno zwrócić …” w pliku testów."""
    asserts = [node for node in ast.walk(ast.parse(test_source)) if isinstance(node, ast.Assert)]
    issues = []
    bare = sum(node.msg is None for node in asserts)
    if bare:
        issues.append(f"{bare} z {len(asserts)} asercji nie ma komunikatu")
    if asserts and not any(node.msg is not None and CALL_MESSAGE in ast.unparse(node.msg) for node in asserts):
        issues.append(f"żadna asercja nie ma komunikatu „{{wywołanie}} {CALL_MESSAGE} …”")
    return issues
