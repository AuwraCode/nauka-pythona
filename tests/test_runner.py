"""Testy uruchamiania pytesta na kodzie użytkownika (app/runner.py)."""

from pathlib import Path

import pytest

from app import runner
from app.runner import run_tests

LESSON = Path(__file__).resolve().parent.parent / "course" / "01-podstawy" / "01-zmienne"

TESTS = '''
import pytest

from solution import add


def test_add():
    assert add(2, 3) == 5, "2 + 3 powinno dać 5"


@pytest.mark.parametrize("a", [0, 1])
def test_add_zero(a):
    assert add(a, 0) == a


@pytest.mark.parametrize("text", ["zażółć"])
def test_add_text(text):
    assert add(text, "") == text
'''

GOOD = "def add(a, b):\n    return a + b\n"
WRONG = "def add(a, b):\n    return a - b\n"


@pytest.fixture
def test_file(tmp_path: Path) -> Path:
    path = tmp_path / "test_solution.py"
    path.write_text(TESTS, encoding="utf-8")
    return path


def test_passing_code(test_file):
    result = run_tests(GOOD, test_file)
    assert result.status == "passed"
    assert (result.passed, result.total) == (4, 4)


def test_failing_code_reports_each_test(test_file):
    result = run_tests(WRONG, test_file)
    assert result.status == "failed"
    assert (result.passed, result.total) == (2, 4)
    outcomes = {test.name: test.outcome for test in result.tests}
    assert outcomes["test_add"] == "failed"
    assert outcomes["test_add_zero[0]"] == "passed"


def test_polish_text_survives_in_messages_and_ids(test_file):
    result = run_tests(WRONG, test_file)
    failed = {test.name: test for test in result.tests}
    assert "2 + 3 powinno dać 5" in failed["test_add"].message
    assert "test_add_text[zażółć]" in failed  # bez escapowania do ż...


def test_syntax_error_is_reported_with_line_number(test_file):
    result = run_tests("def add(a, b)\n    return a + b\n", test_file)
    assert result.status == "error"
    assert "linii 1" in result.summary


def test_missing_function_is_an_import_error(test_file):
    result = run_tests("def sub(a, b):\n    return a - b\n", test_file)
    assert result.status == "error"
    assert "cannot import name 'add'" in result.summary


def test_exception_at_import_time_is_an_error(test_file):
    result = run_tests("raise RuntimeError('bum')\n", test_file)
    assert result.status == "error"
    assert "RuntimeError: bum" in result.summary


def test_infinite_loop_times_out_and_names_the_test(test_file):
    code = "def add(a, b):\n    while True:\n        pass\n"
    result = run_tests(code, test_file, timeout=2)
    assert result.status == "timeout"
    assert "test_add" in result.summary


def test_os_exit_is_not_a_pass(test_file):
    code = "import os\n\n\ndef add(a, b):\n    os._exit(0)\n"
    result = run_tests(code, test_file)
    assert result.status == "error"


def test_parent_pytest_addopts_is_ignored(test_file, monkeypatch):
    monkeypatch.setenv("PYTEST_ADDOPTS", "--collect-only")
    assert run_tests(GOOD, test_file).status == "passed"


def test_temp_directory_paths_are_hidden(test_file):
    result = run_tests("def sub(a, b):\n    return a - b\n", test_file)
    everything = result.summary + result.output + "".join(t.message + t.details for t in result.tests)
    assert "learn-run-" not in everything


def test_marker_runs_only_public_tests(tmp_path):
    path = tmp_path / "test_solution.py"
    path.write_text(TESTS.replace("def test_add():", "@pytest.mark.public\ndef test_add():"), encoding="utf-8")
    full = run_tests(GOOD, path)
    public = run_tests(GOOD, path, marker="public")
    assert (full.status, full.total) == ("passed", 4)
    assert (public.status, public.total) == ("passed", 1)
    assert [test.name for test in public.tests] == ["test_add"]
    assert "PytestUnknownMarkWarning" not in public.output  # marker jest zarejestrowany


def test_failed_assertion_carries_expected_and_actual(test_file):
    result = run_tests(WRONG, test_file)
    failed = {test.name: test for test in result.tests}
    comparison = failed["test_add"].comparison
    assert (comparison.expected, comparison.actual) == ("5", "-1")
    assert (comparison.expected_type, comparison.actual_type) == ("int", "int")
    assert failed["test_add_zero[0]"].comparison is None  # zaliczony test nie ma werdyktu


def test_readable_verdicts_on_lesson_01_01():
    code = (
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
    tests = {test.name: test for test in run_tests(code, LESSON / "test_solution.py").tests}

    rounded = tests["test_format_pln[12.5-12.50 zł]"]
    assert rounded.call == "format_pln(12.5)"
    assert (rounded.comparison.expected, rounded.comparison.actual) == ("'12.50 zł'", "'12.5 zł'")

    approx = tests["test_gross_price[9.99-0.23-12.29]"]
    assert approx.outcome == "passed"

    none = tests["test_receipt_line[Chleb-5-0.23-Chleb: 6.15 zł]"]
    assert (none.comparison.actual, none.comparison.actual_type) == ("None", "NoneType")

    assert tests["test_receipt_line_rejects_text_price"].missing_exception == "TypeError"

    crash = tests["test_parse_amount_rejects_non_text[None]"]
    assert crash.comparison is None
    assert crash.user_line == 8  # linia `return float(text.strip()...)` w kodzie ucznia


def test_approx_comparisons_show_the_plain_number():
    lesson = LESSON.parent / "02-operatory"
    code = "def is_leap_year(y):\n    return True\n\ndef format_duration(s):\n    return ''\n\ndef split_bill(t, p):\n    return t / p\n\ndef clamp(v, l, h):\n    return v\n"
    tests = {test.name: test for test in run_tests(code, lesson / "test_solution.py").tests}
    comparison = tests["test_split_bill[100-3-33.33]"].comparison
    assert (comparison.expected, comparison.actual) == ("33.33", "33.333333333333336")


def test_api_key_never_reaches_the_users_code(test_file, monkeypatch):
    # Kod ucznia działa w środowisku budowanym od zera — klucz API z serwera do niego nie trafia.
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-secret-key-1234")
    path = test_file.parent / "test_solution.py"
    path.write_text("import os\n\ndef test_env():\n    assert 'ANTHROPIC_API_KEY' not in os.environ\n", encoding="utf-8")
    assert run_tests("x = 1\n", path).status == "passed"


def test_windows_environment_keeps_what_python_needs(monkeypatch):
    monkeypatch.setattr(runner, "IS_WINDOWS", True)
    monkeypatch.setenv("SYSTEMROOT", r"C:\Windows")
    monkeypatch.setenv("TEMP", r"C:\Temp")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-secret-key-1234")
    env = runner._clean_env()
    assert (env["SYSTEMROOT"], env["TEMP"]) == (r"C:\Windows", r"C:\Temp")
    assert "ANTHROPIC_API_KEY" not in env
    assert runner._new_process_group() == {"creationflags": getattr(runner.subprocess, "CREATE_NEW_PROCESS_GROUP", 0x200)}


def test_lesson_01_01_solution_passes_and_starter_fails():
    tests = LESSON / "test_solution.py"
    solution = (LESSON / "solution.py").read_text(encoding="utf-8")
    starter = (LESSON / "starter.py").read_text(encoding="utf-8")
    assert run_tests(solution, tests).status == "passed"
    assert run_tests(starter, tests).status == "failed"


NESTED_TESTS = '''\
from solution import VALUE

INNER = "def test_same_name():\\n    assert 'uczeń' == 'inny'\\n"


def test_same_name(pytester):
    pytester.makepyfile(test_inner=INNER)
    pytester.inline_run("-p", "no:cacheprovider")
    assert VALUE == 2, "zewnętrzny test"


def test_without_comparison(pytester):
    pytester.makepyfile(test_inner=INNER.replace("test_same_name", "test_without_comparison"))
    pytester.inline_run("-p", "no:cacheprovider")
    assert False, "zewnętrzny test bez porównania"
'''


def test_nested_pytester_runs_do_not_leak_comparisons(tmp_path):
    # Moduł 05: sprawdzarka uruchamia testy ucznia przez pytester w tym samym procesie.
    # Porównania z testów ucznia nie mogą trafić do testów sprawdzarki o tej samej nazwie.
    path = tmp_path / "test_solution.py"
    path.write_text(NESTED_TESTS, encoding="utf-8")
    result = run_tests("VALUE = 1\n", path)
    tests = {test.name: test for test in result.tests}
    same = tests["test_same_name"].comparison
    assert (same.actual, same.expected) == ("1", "2")
    assert tests["test_without_comparison"].comparison is None
