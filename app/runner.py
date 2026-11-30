"""Uruchamianie testów pytest na kodzie użytkownika w osobnym procesie.

Kod trafia do tymczasowego katalogu jako ``solution.py`` obok kopii ``test_solution.py``
lekcji (albo kodu testów podanego jako tekst — tak działają zadania od AI). Testy importują
``from solution import ...``, więc ten sam plik testów sprawdza kod z edytora, rozwiązanie
wzorcowe i kod startowy.

To nie jest piaskownica: kod działa z uprawnieniami użytkownika. Chronią go timeout,
zabicie całej grupy procesów i odcięcie konfiguracji/zmiennych środowiska aplikacji.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import warnings
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field
from pathlib import Path

TIMEOUT_S = 10.0
IS_WINDOWS = os.name == "nt"
MAX_OUTPUT_CHARS = 20_000
MAX_DETAILS_CHARS = 6_000
TEST_PREFIX = "test_solution.py::"
STATUS_WORDS = ("PASSED", "FAILED", "ERROR", "SKIPPED", "XFAIL", "XPASS")

# Własny pytest.ini odcina konfigurację z katalogów nadrzędnych; opcja z dziwną nazwą
# wyłącza zamianę polskich znaków na ł w nazwach testów z parametrize.
PYTEST_INI = (
    "[pytest]\n"
    "disable_test_id_escaping_and_forfeit_all_rights_to_community_support = true\n"
    "markers =\n"
    "    public: jawny test przykładowy, uruchamiany w trakcie Livecodingu\n"
)

# conftest.py dokładany do katalogu z testami: przy nieudanym `assert actual == expected`
# zapisuje obie wartości (repr + typ), żeby strona mogła pokazać „Oczekiwano / Otrzymano”.
# Konwencja testów kursu: po lewej wynik funkcji, po prawej wartość oczekiwana.
CONFTEST = '''\
import json
from pathlib import Path

_RECORD = {record!r}
_LIMIT = 2000
_HERE = Path(__file__).resolve().parent
_current = {{"test": None}}


def _is_main_run(config):
    # W module 05 pytester uruchamia testy ucznia w tym samym procesie, a ten plik ładuje się także tam.
    # Zapisujemy tylko porównania z głównego przebiegu (uruchomionego w tym katalogu), nie z testów ucznia.
    return Path(config.invocation_params.dir).resolve() == _HERE


def _unwrap(value):
    # pytest.approx(x) -> pokazujemy samo x
    if type(value).__name__.startswith("Approx") and hasattr(value, "expected"):
        return value.expected
    return value


def _show(value):
    text = repr(value)
    return text if len(text) <= _LIMIT else text[:_LIMIT] + "…"


def pytest_runtest_setup(item):
    if _is_main_run(item.config):
        _current["test"] = item.nodeid.split("::", 1)[-1]


def pytest_assertrepr_compare(config, op, left, right):
    if op in ("==", "is") and _is_main_run(config):
        expected = _unwrap(right)
        record = {{
            "test": _current["test"],
            "actual": _show(left),
            "expected": _show(expected),
            "actual_type": type(left).__name__,
            "expected_type": type(expected).__name__,
        }}
        with open(_RECORD, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\\n")
    return None
'''

CALL_RE = re.compile(r"^AssertionError: (.+?) powinno zwrócić", re.DOTALL)
NOT_RAISED_RE = re.compile(r"DID NOT RAISE (?:<class ')?([\w.]+)")
USER_FRAME_RE = re.compile(r"^solution\.py:(\d+): in ", re.MULTILINE)


@dataclass
class Comparison:
    expected: str
    actual: str
    expected_type: str = ""
    actual_type: str = ""


@dataclass
class TestCase:
    __test__ = False  # to nie jest klasa testowa dla pytesta

    name: str
    outcome: str  # passed | failed | error | skipped
    message: str = ""
    details: str = ""
    call: str = ""  # np. "format_pln(12.5)" — z komunikatu testu
    comparison: Comparison | None = None  # oczekiwano / otrzymano z nieudanej asercji
    missing_exception: str = ""  # np. "TypeError", gdy funkcja nie zgłosiła wymaganego wyjątku
    user_line: int | None = None  # linia solution.py, w której wyjątek wyleciał z kodu ucznia


@dataclass
class RunResult:
    status: str  # passed | failed | error | timeout
    summary: str
    passed: int = 0
    total: int = 0
    tests: list[TestCase] = field(default_factory=list)
    output: str = ""
    duration_s: float = 0.0

    def to_dict(self) -> dict:
        return asdict(self)


def run_tests(
    code: str, tests: Path | str, timeout: float = TIMEOUT_S, marker: str | None = None
) -> RunResult:
    """Uruchamia testy na ``code``. ``tests`` to plik test_solution.py (``Path``) albo sam kod
    testów (``str``). Z ``marker`` — tylko testy z tym markerem (np. jawne w Livecodingu)."""
    started = time.monotonic()
    result = _check_syntax(code) or _run_pytest(code, tests, timeout, marker)
    result.duration_s = round(time.monotonic() - started, 2)
    return result


def _check_syntax(code: str) -> RunResult | None:
    """Szybka kontrola składni bez wykonywania kodu (compile nic nie uruchamia)."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            compile(code, "solution.py", "exec")
    except SyntaxError as exc:
        line = (exc.text or "").rstrip("\n")
        caret = " " * max((exc.offset or 1) - 1, 0) + "^" if line else ""
        details = f'File "solution.py", line {exc.lineno}\n    {line}\n    {caret}\n'
        message = f"{type(exc).__name__}: {exc.msg}"
        return RunResult(
            status="error",
            summary=f"Błąd składni w linii {exc.lineno}: {exc.msg}",
            tests=[TestCase("składnia solution.py", "error", message, details + message)],
        )
    except ValueError as exc:  # np. bajt NUL w kodzie
        return RunResult(status="error", summary=f"Nie da się skompilować kodu: {exc}")
    return None


def _run_pytest(code: str, tests: Path | str, timeout: float, marker: str | None) -> RunResult:
    # ignore_cleanup_errors: na Windowsie pliki bywają chwilę zablokowane po zabiciu procesu.
    with tempfile.TemporaryDirectory(prefix="learn-run-", ignore_cleanup_errors=True) as tmp_name:
        tmp = Path(tmp_name)
        (tmp / "solution.py").write_text(code, encoding="utf-8")
        if isinstance(tests, Path):
            shutil.copyfile(tests, tmp / "test_solution.py")
        else:
            (tmp / "test_solution.py").write_text(tests, encoding="utf-8")
        (tmp / "pytest.ini").write_text(PYTEST_INI, encoding="utf-8")
        record = tmp / "comparisons.jsonl"
        (tmp / "conftest.py").write_text(CONFTEST.format(record=str(record)), encoding="utf-8")

        proc = subprocess.Popen(
            _command(marker),
            cwd=tmp,
            env=_clean_env(),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            **_new_process_group(),
        )
        timed_out = False
        try:
            raw, _ = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            _kill_group(proc)
            raw, _ = proc.communicate()  # dane przeczytane przed timeoutem nie giną

        clean = _path_cleaner(tmp)
        output = _truncate(clean(raw.decode("utf-8", errors="replace")))
        if timed_out:
            return _timeout_result(output, timeout)
        tests = _parse_report(tmp / "report.xml", clean)
        if tests:
            _explain_failures(tests, _load_comparisons(record))
        return _build_result(tests, proc.returncode, output)


def _command(marker: str | None = None) -> list[str]:
    selection = ["-m", marker] if marker else []
    return [
        sys.executable,
        "-I",  # ignoruj PYTHON* ze środowiska i user site-packages
        "-X",
        "utf8",
        "-m",
        "pytest",
        "test_solution.py",
        "-v",  # nazwa testu jest wypisywana przed jego startem → wiadomo, co się zawiesiło
        "--tb=short",
        "--no-header",
        "-p",
        "no:cacheprovider",
        # pytester: w module 05 sprawdzarka uruchamia testy napisane przez ucznia na kilku implementacjach.
        "-p",
        "pytester",
        "--basetemp=.pytest-tmp",
        "--junitxml=report.xml",
        *selection,
    ]


# Zmienne, bez których Python na Windowsie nie wystartuje albo nie znajdzie katalogu tymczasowego.
WINDOWS_ENV_KEYS = ("SYSTEMROOT", "WINDIR", "TEMP", "TMP", "USERPROFILE", "PATHEXT", "COMSPEC", "LOCALAPPDATA", "APPDATA")


def _clean_env() -> dict[str, str]:
    """Środowisko budowane od zera — PYTEST_ADDOPTS, klucze API itp. z sesji aplikacji nie przeciekną."""
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"}
    if IS_WINDOWS:
        env.update({key: os.environ[key] for key in WINDOWS_ENV_KEYS if key in os.environ})
    else:
        env["HOME"] = os.environ.get("HOME", tempfile.gettempdir())
        env["TMPDIR"] = tempfile.gettempdir()
    return env


def _new_process_group() -> dict:
    """Testy w osobnej grupie procesów, żeby przy timeoucie zabić też procesy potomne."""
    if IS_WINDOWS:
        # Stała istnieje tylko w Pythonie na Windowsie; 0x200 to jej wartość.
        return {"creationflags": getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x200)}
    return {"start_new_session": True}


def _kill_group(proc: subprocess.Popen) -> None:
    if IS_WINDOWS:
        # /T zabija całe drzewo procesów, /F bez pytania.
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
        proc.kill()
        return
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def _path_cleaner(tmp: Path):
    """Usuwa ścieżkę katalogu tymczasowego z komunikatów (także wariant /private/var/...)."""
    prefixes = sorted({str(tmp), os.path.realpath(tmp)}, key=len, reverse=True)

    def clean(text: str) -> str:
        for prefix in prefixes:
            text = text.replace(prefix + os.sep, "").replace(prefix, ".")
        return text

    return clean


def _truncate(text: str, limit: int = MAX_OUTPUT_CHARS) -> str:
    if len(text) <= limit:
        return text
    head, tail = limit // 4, limit - limit // 4
    skipped = len(text) - head - tail
    return f"{text[:head]}\n\n… (pominięto {skipped} znaków) …\n\n{text[-tail:]}"


def _parse_report(report: Path, clean) -> list[TestCase] | None:
    if not report.is_file():
        return None
    try:
        root = ET.parse(report).getroot()
    except ET.ParseError:
        return None
    tests = []
    for case in root.iter("testcase"):
        outcome, message, details = "passed", "", ""
        for tag, label in (("failure", "failed"), ("error", "error"), ("skipped", "skipped")):
            element = case.find(tag)
            if element is not None:
                outcome = label
                message = clean(element.get("message", ""))
                details = clean(element.text or "")
                break
        name = case.get("name", "?")
        if message == "collection failure":
            name, message = "import solution.py", _last_error_line(details) or message
        tests.append(TestCase(name, outcome, message, _truncate(details, MAX_DETAILS_CHARS)))
    return tests


def _load_comparisons(path: Path) -> dict[str, Comparison]:
    """Pierwsze nieudane porównanie każdego testu (zapisane przez conftest.py)."""
    comparisons: dict[str, Comparison] = {}
    if not path.is_file():
        return comparisons
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            data = json.loads(line)
        except json.JSONDecodeError:
            continue
        if data.get("test") and data["test"] not in comparisons:
            comparisons[data["test"]] = Comparison(
                expected=data["expected"],
                actual=data["actual"],
                expected_type=data.get("expected_type", ""),
                actual_type=data.get("actual_type", ""),
            )
    return comparisons


def _explain_failures(tests: list[TestCase], comparisons: dict[str, Comparison]) -> None:
    """Dokłada do nieudanych testów dane do czytelnego widoku: wywołanie, oczekiwano/otrzymano,
    brakujący wyjątek albo linię Twojego kodu, w której poleciał wyjątek."""
    for test in tests:
        if test.outcome == "passed":
            continue
        test.comparison = comparisons.get(test.name)
        call = CALL_RE.match(test.message)
        if call:
            test.call = call.group(1).strip()
        not_raised = NOT_RAISED_RE.search(test.message)
        if not_raised:
            test.missing_exception = not_raised.group(1).rsplit(".", 1)[-1]
        frames = USER_FRAME_RE.findall(test.details)
        if frames and not test.comparison:
            test.user_line = int(frames[-1])  # najgłębsza ramka w kodzie ucznia


def _last_error_line(longrepr: str) -> str:
    """Z tracebacku pytesta wyciąga ostatnią linię ``E   Wyjątek: komunikat``."""
    lines = [line[1:].strip() for line in longrepr.splitlines() if line.startswith("E ")]
    return lines[-1] if lines else ""


def _build_result(tests: list[TestCase] | None, returncode: int, output: str) -> RunResult:
    if not tests:
        reason = "nie znaleziono żadnych testów" if tests == [] else "brak raportu z testów"
        return RunResult(
            status="error",
            summary=f"Testy nie zakończyły się poprawnie ({reason}, kod wyjścia {returncode}).",
            output=output,
        )
    passed = sum(t.outcome == "passed" for t in tests)
    total = len(tests)
    import_error = next((t for t in tests if t.name == "import solution.py"), None)
    if import_error:
        status, summary = "error", f"Twojego kodu nie da się zaimportować: {import_error.message}"
    elif passed == total and returncode == 0:
        status, summary = "passed", f"Wszystkie testy zaliczone ({passed}/{total})."
    elif passed == total:
        status, summary = "error", f"pytest zakończył się kodem {returncode}, choć testy przeszły."
    else:
        status, summary = "failed", f"Zaliczone testy: {passed}/{total}."
    return RunResult(status=status, summary=summary, passed=passed, total=total, tests=tests, output=output)


def _timeout_result(output: str, timeout: float) -> RunResult:
    summary = f"Przekroczono limit czasu ({timeout:g} s) — sprawdź, czy nie masz nieskończonej pętli."
    hung = _hung_test(output)
    if hung:
        summary += f" Zawiesił się test: {hung}"
    return RunResult(status="timeout", summary=summary, output=output)


def _hung_test(output: str) -> str | None:
    """W trybie -v ostatnia linia z nazwą testu bez statusu to test, który się nie skończył."""
    lines = [line.strip() for line in output.splitlines() if line.startswith(TEST_PREFIX)]
    if not lines or any(word in lines[-1] for word in STATUS_WORDS):
        return None
    return lines[-1][len(TEST_PREFIX):].strip()
