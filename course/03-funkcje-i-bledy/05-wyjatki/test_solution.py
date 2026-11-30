import pytest

from solution import run_logged, safe_divide, safe_get, sum_valid


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        (10, 4, 2.5),
        (1, 3, 0.3333333333333333),
        (-9, 3, -3.0),
        (7.5, 2.5, 3.0),
        (0, 5, 0.0),  # zero w liczniku jest w porządku
    ],
)
def test_safe_divide(a, b, expected):
    result = safe_divide(a, b)
    assert result == pytest.approx(expected), (
        f"safe_divide({a!r}, {b!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(("a", "b"), [(5, 0), (0, 0), (5, 0.0), (-2.5, 0)])
def test_safe_divide_by_zero_returns_none(a, b):
    result = safe_divide(a, b)
    assert result is None, f"safe_divide({a!r}, {b!r}) powinno zwrócić None, a zwróciło {result!r}"


@pytest.mark.parametrize(("a", "b"), [("10", 2), (10, None), (None, 0), ([10], 2)])
def test_safe_divide_does_not_hide_type_errors(a, b):
    # Łap tylko ZeroDivisionError — zły typ to błąd w programie, którego nie wolno ukrywać.
    with pytest.raises(TypeError):
        safe_divide(a, b)


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        (["10", " 5 ", "abc", "-3", "", "4.5"], (12, ["abc", "", "4.5"])),
        (["1", "2", "3"], (6, [])),
        (["  42", "+7", "0"], (49, [])),
        (["x", "y"], (0, ["x", "y"])),  # same błędne — suma zero
        (["12a", "3"], (3, ["12a"])),
        ([], (0, [])),  # pusta lista
    ],
)
def test_sum_valid(values, expected):
    result = sum_valid(values)
    assert result == expected, f"sum_valid({values!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("values", [None, ["1", None], ["1", ["2"]]])
def test_sum_valid_does_not_catch_type_errors(values):
    with pytest.raises(TypeError):
        sum_valid(values)


DATA = {"user": {"name": "Ala", "langs": ["python", "sql"]}, "active": True}


@pytest.mark.parametrize(
    ("data", "path", "kwargs", "expected"),
    [
        (DATA, ("user", "name"), {}, "Ala"),
        (DATA, ("user", "langs", 1), {}, "sql"),  # klucze i indeksy na zmianę
        (DATA, ("user", "langs", -1), {}, "sql"),  # ujemny indeks działa jak zwykle
        ([10, [20, 30]], (1, 0), {}, 20),
        (DATA, (), {}, DATA),  # pusta ścieżka — całe dane
        (DATA, ("user", "age"), {}, None),  # brak klucza, domyślne default
        (DATA, ("user", "age"), {"default": 0}, 0),
        (DATA, ("user", "langs", 5), {"default": "?"}, "?"),  # indeks poza listą
        (DATA, ("user", "name", "first"), {"default": "?"}, "?"),  # napisu nie indeksuje się napisem
        (DATA, ("active", "x"), {"default": "brak"}, "brak"),  # True nie da się indeksować
        (None, ("x",), {"default": -1}, -1),
        (DATA, (["user"],), {"default": "zły klucz"}, "zły klucz"),  # lista nie może być kluczem
        ({"a": None}, ("a",), {"default": 5}, None),  # zapisane None to prawdziwa wartość
    ],
)
def test_safe_get(data, path, kwargs, expected):
    result = safe_get(data, *path, **kwargs)
    parts = [repr(data)] + [repr(key) for key in path] + [f"{key}={value!r}" for key, value in kwargs.items()]
    call = f"safe_get({', '.join(parts)})"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def raise_value_error():
    raise ValueError("zła wartość")


def divide_by_zero():
    return 1 / 0


def read_missing_key():
    return {}["brak"]


@pytest.mark.parametrize(
    ("func", "call", "expected_result", "expected_log"),
    [
        (lambda: 42, "run_logged(lambda: 42, log)", 42, ["start", "sukces", "koniec"]),
        # None zwrócone przez func to też sukces
        (lambda: None, "run_logged(lambda: None, log)", None, ["start", "sukces", "koniec"]),
        (raise_value_error, "run_logged(raise_value_error, log)", None, ["start", "błąd: zła wartość", "koniec"]),
        (
            lambda: int("abc"),
            "run_logged(lambda: int('abc'), log)",
            None,
            ["start", "błąd: invalid literal for int() with base 10: 'abc'", "koniec"],
        ),
    ],
    ids=["returns-42", "returns-none", "value-error", "int-of-text"],
)
def test_run_logged(func, call, expected_result, expected_log):
    log = []
    result = run_logged(func, log)
    assert result == expected_result, f"{call} powinno zwrócić {expected_result!r}, a zwróciło {result!r}"
    assert log == expected_log, f"log po {call} powinno zwrócić {expected_log!r}, a zwróciło {log!r}"


@pytest.mark.parametrize(
    ("func", "error"),
    [(divide_by_zero, ZeroDivisionError), (read_missing_key, KeyError)],
    ids=["zero-division", "key-error"],
)
def test_run_logged_lets_other_errors_through(func, error):
    log = []
    with pytest.raises(error):
        run_logged(func, log)
    # Nawet gdy wyjątek leci dalej, finally zdąży dopisać "koniec".
    assert log == ["start", "koniec"], (
        f"log po run_logged({func.__name__}, log) powinno zwrócić ['start', 'koniec'], a zwróciło {log!r}"
    )


def test_run_logged_appends_to_existing_log():
    log = ["poprzedni wpis"]
    run_logged(lambda: 1, log)
    expected = ["poprzedni wpis", "start", "sukces", "koniec"]
    assert log == expected, f"log po run_logged(lambda: 1, log) powinno zwrócić {expected!r}, a zwróciło {log!r}"


@pytest.mark.parametrize("func", [5, None, "func"])
def test_run_logged_rejects_non_callable(func):
    log = []
    with pytest.raises(TypeError):
        run_logged(func, log)
    assert log == [], f"log po run_logged({func!r}, log) powinno zwrócić [], a zwróciło {log!r}"
