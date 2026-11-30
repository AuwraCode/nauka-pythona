import pytest

from solution import apply_operation, filter_map, pipeline, sort_words


@pytest.mark.parametrize(
    ("a", "op", "b", "expected"),
    [
        (2, "+", 3, 5),
        (10, "-", 4.5, 5.5),
        (6, "*", 7, 42),
        (7, "/", 2, 3.5),
        (9, "/", 3, 3.0),
        (3, "max", 8, 8),
        (3, "min", 8, 3),
        (-2, "max", -5, -2),
        (1.5, "+", 2.25, 3.75),
    ],
)
def test_apply_operation(a, op, b, expected):
    result = apply_operation(a, op, b)
    assert result == pytest.approx(expected), (
        f"apply_operation({a!r}, {op!r}, {b!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("op", ["%", "plus", "", "MAX"])
def test_apply_operation_rejects_unknown_operation(op):
    with pytest.raises(ValueError, match="nieznana operacja"):
        apply_operation(2, op, 3)


@pytest.mark.parametrize("op", [None, 5, ["+"]])
def test_apply_operation_rejects_non_text_operation(op):
    with pytest.raises(TypeError):
        apply_operation(2, op, 3)


@pytest.mark.parametrize(("a", "b"), [("2", 3), (2, None), (True, 3), (2, [3])])
def test_apply_operation_rejects_non_numbers(a, b):
    with pytest.raises(TypeError):
        apply_operation(a, "+", b)


def test_apply_operation_division_by_zero():
    with pytest.raises(ZeroDivisionError):
        apply_operation(1, "/", 0)


@pytest.mark.parametrize(
    ("words", "expected"),
    [
        (["kot", "Ala", "pies", "be"], ["pies", "Ala", "kot", "be"]),
        (["cat", "Bee", "ant", "Zebra"], ["Zebra", "ant", "Bee", "cat"]),  # wielkość liter bez znaczenia
        (["python", "go", "java", "c", "rust"], ["python", "java", "rust", "go", "c"]),
        (["ala", "Ala"], ["ala", "Ala"]),  # identyczny klucz — zostaje kolejność z wejścia
        (["a"], ["a"]),
        ([], []),
    ],
)
def test_sort_words(words, expected):
    result = sort_words(words)
    assert result == expected, f"sort_words({words!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_sort_words_does_not_modify_input():
    words = ["kot", "Ala", "pies", "be"]
    sort_words(words)
    assert words == ["kot", "Ala", "pies", "be"], (
        f"words po sort_words(words) powinno zwrócić ['kot', 'Ala', 'pies', 'be'], a zwróciło {words!r}"
    )


@pytest.mark.parametrize("words", [None, ["kot", 5], ["kot", None]])
def test_sort_words_rejects_non_text(words):
    with pytest.raises(TypeError):
        sort_words(words)


@pytest.mark.parametrize(
    ("items", "predicate", "transform", "call", "expected"),
    [
        ([1, -2, 3, -4], lambda x: x > 0, lambda x: x * 10, "lambda x: x > 0, lambda x: x * 10", [10, 30]),
        (["kot", "", "pies"], bool, str.upper, "bool, str.upper", ["KOT", "PIES"]),
        (["3", "x", "12"], str.isdigit, int, "str.isdigit, int", [3, 12]),
        ([0, 1, 2], lambda x: False, str, "lambda x: False, str", []),  # nic nie przeszło filtra
        ([], bool, str, "bool, str", []),  # pusta lista
    ],
    ids=["positive-times-ten", "non-empty-upper", "digits-to-int", "nothing-passes", "empty-list"],
)
def test_filter_map(items, predicate, transform, call, expected):
    result = filter_map(items, predicate, transform)
    assert result == expected, f"filter_map({items!r}, {call}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(("predicate", "transform"), [(None, str), (bool, "upper"), (True, str), (bool, 5)])
def test_filter_map_rejects_non_callable(predicate, transform):
    # Błąd także dla pustej listy — sprawdź argumenty, zanim zaczniesz przetwarzać.
    with pytest.raises(TypeError):
        filter_map([], predicate, transform)


def test_filter_map_rejects_none_items():
    with pytest.raises(TypeError):
        filter_map(None, bool, str)


@pytest.mark.parametrize(
    ("funcs", "call", "value", "expected"),
    [
        ((str.strip, str.lower), "str.strip, str.lower", "  ABC ", "abc"),
        ((abs, str), "abs, str", -5, "5"),
        ((lambda x: x + 1, lambda x: x * 2), "lambda x: x + 1, lambda x: x * 2", 3, 8),  # (3 + 1) * 2
        ((lambda x: x * 2, lambda x: x + 1), "lambda x: x * 2, lambda x: x + 1", 3, 7),  # 3 * 2 + 1
        ((str.strip, str.split, len), "str.strip, str.split, len", "  ala ma kota ", 3),
        ((), "", 42, 42),  # bez funkcji wartość wraca bez zmian
    ],
    ids=["strip-lower", "abs-str", "add-then-double", "double-then-add", "count-words", "no-functions"],
)
def test_pipeline(funcs, call, value, expected):
    run = pipeline(*funcs)
    assert callable(run), f"pipeline({call}) powinno zwrócić funkcję, a zwróciło {run!r}"
    result = run(value)
    assert result == expected, f"pipeline({call})({value!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_pipeline_can_be_nested():
    inner = pipeline(lambda x: x + 1, lambda x: x * 2)
    outer = pipeline(inner, str)
    assert callable(outer), f"pipeline(inner, str) powinno zwrócić funkcję, a zwróciło {outer!r}"
    result = outer(4)
    assert result == "10", f"pipeline(inner, str)(4) powinno zwrócić '10', a zwróciło {result!r}"


@pytest.mark.parametrize("funcs", [(str.strip, "lower"), (None,), (abs, 5, str)])
def test_pipeline_rejects_non_callable(funcs):
    # Błąd ma polecieć już przy budowaniu pipeline'u, a nie dopiero przy jego uruchomieniu.
    with pytest.raises(TypeError):
        pipeline(*funcs)
