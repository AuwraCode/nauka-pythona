import time

import pytest

from solution import count_calls, retry, timed


def sample(a, b=1):
    """Dodaje a i b."""
    return a + b


def nap(seconds):
    """Śpi podaną liczbę sekund."""
    time.sleep(seconds)
    return "wyspany"


def fail():
    raise ValueError("coś poszło nie tak")


def make_flaky(failures, error=ValueError):
    """Funkcja, której pierwsze `failures` wywołań kończy się wyjątkiem, a kolejne zwracają "ok".

    Zwraca (funkcja, lista wywołań) — z listy widać, ile razy i z jakimi argumentami ją wywołano.
    """
    calls = []

    def flaky(*args, **kwargs):
        calls.append((args, kwargs))
        if len(calls) <= failures:
            raise error(f"próba {len(calls)}")
        return "ok"

    return flaky, calls


def check_function(result, call):
    assert callable(result), f"{call} powinno zwrócić funkcję, a zwróciło {result!r}"


def check_metadata(decorated, call):
    check_function(decorated, call)
    name = decorated.__name__
    assert name == "sample", f"{call}.__name__ powinno zwrócić 'sample', a zwróciło {name!r} — użyj functools.wraps"
    doc = decorated.__doc__
    assert doc == "Dodaje a i b.", f"{call}.__doc__ powinno zwrócić 'Dodaje a i b.', a zwróciło {doc!r}"


# --- count_calls ---------------------------------------------------------------


def test_count_calls_keeps_metadata():
    check_metadata(count_calls(sample), "count_calls(sample)")


@pytest.mark.parametrize(
    ("args", "kwargs", "expected"),
    [((2, 3), {}, 5), ((2,), {}, 3), ((), {"a": 1, "b": 2}, 3)],
)
def test_count_calls_passes_arguments_and_result(args, kwargs, expected):
    decorated = count_calls(sample)
    check_function(decorated, "count_calls(sample)")
    result = decorated(*args, **kwargs)
    assert result == expected, (
        f"count_calls(sample)(*{args!r}, **{kwargs!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_count_calls_counts():
    decorated = count_calls(sample)
    check_function(decorated, "count_calls(sample)")
    result = getattr(decorated, "calls", None)
    assert result == 0, f"calls przed pierwszym wywołaniem powinno zwrócić 0, a zwróciło {result!r}"
    for number in range(3):
        decorated(number)
    result = decorated.calls
    assert result == 3, f"calls po trzech wywołaniach powinno zwrócić 3, a zwróciło {result!r}"


def test_count_calls_counters_are_independent():
    first = count_calls(sample)
    second = count_calls(nap)
    check_function(first, "count_calls(sample)")
    first(1)
    first(2)
    second(0)
    result = (first.calls, second.calls)
    assert result == (2, 1), f"(first.calls, second.calls) powinno zwrócić (2, 1), a zwróciło {result!r}"


def test_count_calls_counts_failed_calls():
    decorated = count_calls(fail)
    check_function(decorated, "count_calls(fail)")
    with pytest.raises(ValueError):
        decorated()
    result = decorated.calls
    assert result == 1, f"calls po wywołaniu, które zgłosiło wyjątek, powinno zwrócić 1, a zwróciło {result!r}"


@pytest.mark.parametrize("func", [5, None, "sample"])
def test_count_calls_rejects_non_callable(func):
    with pytest.raises(TypeError):
        count_calls(func)


# --- timed ---------------------------------------------------------------------


def test_timed_keeps_metadata():
    check_metadata(timed(sample), "timed(sample)")


def test_timed_passes_arguments_and_result():
    decorated = timed(sample)
    check_function(decorated, "timed(sample)")
    result = decorated(2, b=5)
    assert result == 7, f"timed(sample)(2, b=5) powinno zwrócić 7, a zwróciło {result!r}"


def test_timed_duration_is_none_before_first_call():
    decorated = timed(sample)
    check_function(decorated, "timed(sample)")
    result = getattr(decorated, "last_duration", "brak atrybutu")
    assert result is None, f"last_duration przed pierwszym wywołaniem powinno zwrócić None, a zwróciło {result!r}"


def test_timed_measures_sleep():
    decorated = timed(nap)
    check_function(decorated, "timed(nap)")
    result = decorated(0.02)
    assert result == "wyspany", f"timed(nap)(0.02) powinno zwrócić 'wyspany', a zwróciło {result!r}"
    duration = decorated.last_duration
    assert isinstance(duration, float), (
        f"last_duration po timed(nap)(0.02) powinno zwrócić float, a zwróciło {duration!r}"
    )
    assert duration >= 0.01, f"last_duration po 0.02 s snu powinno zwrócić co najmniej 0.01, a zwróciło {duration!r}"


def test_timed_fast_call_is_short():
    decorated = timed(sample)
    check_function(decorated, "timed(sample)")
    decorated(1)
    duration = decorated.last_duration
    assert isinstance(duration, float) and 0 <= duration < 1, (
        f"last_duration po timed(sample)(1) powinno zwrócić float z przedziału [0, 1), a zwróciło {duration!r}"
    )


def test_timed_records_duration_when_function_fails():
    decorated = timed(fail)
    check_function(decorated, "timed(fail)")
    with pytest.raises(ValueError, match="coś poszło nie tak"):
        decorated()
    duration = decorated.last_duration
    assert isinstance(duration, float) and duration >= 0, (
        f"last_duration po nieudanym timed(fail)() powinno zwrócić float >= 0, a zwróciło {duration!r}"
    )


@pytest.mark.parametrize("func", [5, None, "sample"])
def test_timed_rejects_non_callable(func):
    with pytest.raises(TypeError):
        timed(func)


# --- retry ---------------------------------------------------------------------


def apply_retry(func, **options):
    decorator = retry(**options)
    shown = ", ".join(f"{key}={value!r}" for key, value in options.items())
    check_function(decorator, f"retry({shown})")
    decorated = decorator(func)
    check_function(decorated, f"retry({shown})(func)")
    return decorated


def test_retry_keeps_metadata():
    decorator = retry()
    check_function(decorator, "retry()")
    check_metadata(decorator(sample), "retry()(sample)")


@pytest.mark.parametrize(
    ("failures", "options", "expected_calls"),
    [
        (0, {"times": 3}, 1),  # sukces od razu — bez ponowień
        (2, {"times": 3}, 3),  # dwie porażki, trzecia próba się udaje
        (2, {}, 3),  # domyślnie times=3
        (1, {"times": 2, "exceptions": ValueError}, 2),  # jedna klasa zamiast krotki
        (1, {"times": 2, "exceptions": (KeyError, ValueError)}, 2),
    ],
    ids=["first-try", "third-try", "default-times", "single-class", "tuple-of-classes"],
)
def test_retry_succeeds(failures, options, expected_calls):
    flaky, calls = make_flaky(failures)
    decorated = apply_retry(flaky, **options)
    result = decorated()
    assert result == "ok", f"funkcja z retry({options!r}) powinno zwrócić 'ok', a zwróciło {result!r}"
    assert len(calls) == expected_calls, (
        f"liczba wywołań przy {failures} porażkach i retry({options!r}) powinno zwrócić {expected_calls}, "
        f"a zwróciło {len(calls)}"
    )


def test_retry_catches_subclasses():
    # ConnectionError dziedziczy po OSError, więc też jest ponawiany.
    flaky, calls = make_flaky(2, error=ConnectionError)
    decorated = apply_retry(flaky, times=3, exceptions=(OSError,))
    result = decorated()
    assert result == "ok", f"retry(times=3, exceptions=(OSError,)) powinno zwrócić 'ok', a zwróciło {result!r}"


@pytest.mark.parametrize(("times", "expected_message"), [(3, "próba 3"), (1, "próba 1"), (5, "próba 5")])
def test_retry_gives_up_and_raises_last_error(times, expected_message):
    flaky, calls = make_flaky(10)
    decorated = apply_retry(flaky, times=times)
    with pytest.raises(ValueError, match=expected_message):
        decorated()
    assert len(calls) == times, (
        f"liczba wywołań przy retry(times={times}) powinno zwrócić {times}, a zwróciło {len(calls)}"
    )


def test_retry_does_not_retry_other_exceptions():
    flaky, calls = make_flaky(10)  # zgłasza ValueError
    decorated = apply_retry(flaky, times=3, exceptions=(KeyError,))
    with pytest.raises(ValueError, match="próba 1"):
        decorated()
    assert len(calls) == 1, (
        f"liczba wywołań przy wyjątku spoza exceptions powinno zwrócić 1, a zwróciło {len(calls)}"
    )


def test_retry_passes_arguments_to_every_attempt():
    flaky, calls = make_flaky(1)
    decorated = apply_retry(flaky, times=2)
    decorated(1, x=2)
    expected = [((1,), {"x": 2}), ((1,), {"x": 2})]
    assert calls == expected, f"argumenty kolejnych prób powinno zwrócić {expected!r}, a zwróciło {calls!r}"


@pytest.mark.parametrize("times", [0, -1])
def test_retry_rejects_too_few_attempts(times):
    with pytest.raises(ValueError):
        retry(times=times)


@pytest.mark.parametrize("times", ["3", 2.5, True, None])
def test_retry_rejects_non_int_times(times):
    with pytest.raises(TypeError):
        retry(times=times)


def test_retry_without_parentheses_fails_clearly():
    # @retry zamiast @retry(): funkcja trafia do parametru times.
    with pytest.raises(TypeError):
        retry(sample)
