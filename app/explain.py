"""Przycisk „Wyjaśnij mój błąd”: Claude tłumaczy po polsku, dlaczego testy nie przechodzą.

Wymaga klucza Anthropic API (wklejonego w Ustawieniach albo w zmiennej ANTHROPIC_API_KEY)
i internetu.
Model dostaje treść lekcji, kod ucznia i wyniki testów — nigdy rozwiązanie wzorcowe,
więc nie może go zdradzić przed zaliczeniem lekcji.
"""

from __future__ import annotations

import os

import anthropic

from app.runner import RunResult, TestCase

DEFAULT_MODEL = "claude-opus-5-5"  # można zmienić zmienną LEARN_AI_MODEL
# Modele, dla których API obsługuje serwerowy fallback po odmowie odpowiedzi.
FALLBACK_MODELS = {"claude-fable-5-2", "claude-fable-5-1", "claude-opus-5-5", "claude-opus-5", "claude-sonnet-5-5"}
MAX_FAILURES = 8  # tyle nieudanych testów trafia do pytania — wystarczy, żeby znaleźć wzorzec
MAX_TEXT_CHARS = 700

MISSING_KEY = "Brak klucza Anthropic API — wklej go w Ustawieniach (link w górnym pasku)."

SYSTEM_PROMPT = """\
Jesteś cierpliwym mentorem, który uczy Pythona osobę zaczynającą od podstaw. Piszesz po polsku.

Dostajesz treść lekcji z zadaniem, kod ucznia (plik solution.py, z numerami linii) i testy, \
które nie przechodzą. Wyjaśnij błąd tak, żeby uczeń zrozumiał jego przyczynę, a nie tylko \
poprawił wynik:
1. Wskaż konkretne miejsce w kodzie ucznia, które powoduje problem (numer linii).
2. Wyjaśnij, dlaczego Python zachowuje się w ten sposób — nawiąż do pojęć z lekcji.
3. Podpowiedz, jak to naprawić: kierunek albo poprawka jednej, dwóch linii.

Zasady:
- Nie pisz gotowego rozwiązania całej funkcji ani kodu funkcji, które dopiero są do napisania.
- Gdy błędów jest kilka, zacznij od tego, który psuje najwięcej testów; pozostałe wymień krótko na końcu.
- Opieraj się na kodzie i wynikach testów, nie zgaduj.
- Do 200 słów. Krótkie akapity; kod w `backtickach` albo krótkich blokach ```python.
- Zwracaj się do ucznia w drugiej osobie, w trybie rozkazującym albo w czasie teraźniejszym — \
bez form rodzajowych („zrobiłeś”, „zrobiłaś”).
"""


class ExplainError(Exception):
    """Błąd z komunikatem gotowym do pokazania na stronie (wspólny dla funkcji korzystających z Claude)."""


def _shorten(text: str, limit: int = MAX_TEXT_CHARS) -> str:
    text = text.strip()
    return text if len(text) <= limit else text[:limit] + " …"


def describe_failure(test: TestCase) -> str:
    lines = [f"- {test.name}"]
    if test.call:
        lines.append(f"  wywołanie: {test.call}")
    if test.comparison:
        cmp = test.comparison
        lines.append(f"  oczekiwano: {_shorten(cmp.expected)} (typ {cmp.expected_type})")
        lines.append(f"  otrzymano: {_shorten(cmp.actual)} (typ {cmp.actual_type})")
    elif test.missing_exception:
        lines.append(f"  oczekiwano zgłoszenia wyjątku {test.missing_exception}, ale funkcja go nie zgłosiła")
    elif test.message:
        lines.append(f"  błąd: {_shorten(test.message)}")
    if test.user_line:
        lines.append(f"  wyjątek poleciał w linii {test.user_line} pliku solution.py")
    return "\n".join(lines)


def build_prompt(code: str, result: RunResult) -> str:
    numbered = "\n".join(f"{number:>3}| {line}" for number, line in enumerate(code.splitlines(), start=1))
    failures = [test for test in result.tests if test.outcome != "passed"]
    report = [f"Podsumowanie: {result.summary}"]
    report += [describe_failure(test) for test in failures[:MAX_FAILURES]]
    if len(failures) > MAX_FAILURES:
        report.append(f"… i {len(failures) - MAX_FAILURES} kolejnych nieudanych testów.")
    if not result.tests and result.output:  # timeout albo błąd bez raportu
        report.append(f"Output pytesta (końcówka):\n{result.output[-1500:]}")
    return (
        f"<kod_ucznia>\n{numbered}\n</kod_ucznia>\n\n"
        f"<wyniki_testow>\n" + "\n".join(report) + "\n</wyniki_testow>\n\n"
        "Wyjaśnij mi, co jest nie tak."
    )


def current_model() -> str:
    return os.environ.get("LEARN_AI_MODEL", DEFAULT_MODEL)


def client_for(api_key: str | None) -> anthropic.Anthropic:
    # Bez klucza z Ustawień SDK sam szuka poświadczeń (np. ANTHROPIC_API_KEY ze środowiska).
    return anthropic.Anthropic(api_key=api_key) if api_key else anthropic.Anthropic()


def translate_error(exc: Exception, model: str) -> ExplainError:
    """Błędy SDK → komunikaty po polsku (od najbardziej szczegółowego)."""
    if isinstance(exc, anthropic.AuthenticationError):
        return ExplainError("Klucz Anthropic API jest nieprawidłowy — wklej go ponownie w Ustawieniach.")
    if isinstance(exc, anthropic.PermissionDeniedError):
        return ExplainError("Ten klucz API nie ma dostępu do wybranego modelu.")
    if isinstance(exc, anthropic.NotFoundError):
        return ExplainError(f"Model {model} jest niedostępny dla tego klucza — sprawdź LEARN_AI_MODEL.")
    if isinstance(exc, anthropic.RateLimitError):
        return ExplainError("Za dużo zapytań naraz albo wyczerpany limit konta — spróbuj ponownie za minutę.")
    if isinstance(exc, anthropic.APIStatusError):
        if exc.status_code >= 500:
            return ExplainError("Serwery Anthropic są chwilowo przeciążone — spróbuj ponownie za chwilę.")
        return ExplainError(f"API odrzuciło zapytanie ({exc.status_code}): {exc.message}")
    if isinstance(exc, anthropic.APIConnectionError):
        return ExplainError("Brak połączenia z API Anthropic — sprawdź internet.")
    if isinstance(exc, TypeError) and "authentication" in str(exc).lower():
        # SDK bez żadnych poświadczeń zgłasza TypeError dopiero przy wywołaniu.
        return ExplainError(MISSING_KEY)
    raise exc


def check_key(api_key: str | None) -> str:
    """Sprawdza klucz bez kosztów — pyta tylko o model (GET /v1/models/{id})."""
    model = current_model()
    try:
        client_for(api_key).models.retrieve(model)
    except (anthropic.AnthropicError, TypeError) as exc:
        raise translate_error(exc, model) from exc
    return f"Klucz działa — model {model} jest dostępny."


def explain_failures(lesson_markdown: str, code: str, result: RunResult, api_key: str | None = None) -> str:
    """Zwraca wyjaśnienie w Markdownie albo zgłasza ExplainError z czytelnym komunikatem."""
    model = current_model()
    fallback = (
        {"betas": ["server-side-fallback-2026-07-01"], "fallbacks": "default"} if model in FALLBACK_MODELS else {}
    )
    client = client_for(api_key)
    try:
        response = client.beta.messages.create(
            model=model,
            max_tokens=16000,
            output_config={"effort": "medium"},
            system=[
                {"type": "text", "text": SYSTEM_PROMPT},
                # Stały dla danej lekcji — trafia do pamięci podręcznej promptu.
                {"type": "text", "text": f"<lekcja>\n{lesson_markdown}\n</lekcja>", "cache_control": {"type": "ephemeral"}},
            ],
            messages=[{"role": "user", "content": build_prompt(code, result)}],
            **fallback,
        )
    except (anthropic.AnthropicError, TypeError) as exc:
        raise translate_error(exc, model) from exc

    if response.stop_reason == "refusal":
        raise ExplainError("Model odmówił odpowiedzi na to zapytanie.")
    text = "".join(block.text for block in response.content if block.type == "text").strip()
    if not text:
        raise ExplainError("Model nie zwrócił wyjaśnienia — spróbuj ponownie.")
    if response.stop_reason == "max_tokens":
        text += "\n\n*(Odpowiedź została ucięta.)*"
    return text
