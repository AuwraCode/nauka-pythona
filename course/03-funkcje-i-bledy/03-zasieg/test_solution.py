import pytest

from solution import make_counter, make_history, make_multipliers, make_running_average


def check_function(result, call):
    """Fabryka ma zwrócić funkcję — inaczej dalsza część testu nie ma sensu."""
    assert callable(result), f"{call} powinno zwrócić funkcję, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("args", "kwargs", "expected"),
    [
        ((), {}, [1, 2, 3, 4]),  # wartości domyślne: start=0, step=1
        ((10, 5), {}, [15, 20, 25, 30]),
        ((), {"step": -1}, [-1, -2, -3, -4]),  # licznik w dół
        ((-3,), {}, [-2, -1, 0, 1]),
        ((100,), {"step": 25}, [125, 150, 175, 200]),
    ],
)
def test_make_counter(args, kwargs, expected):
    parts = [repr(arg) for arg in args] + [f"{key}={value!r}" for key, value in kwargs.items()]
    call = f"make_counter({', '.join(parts)})"
    counter = make_counter(*args, **kwargs)
    check_function(counter, call)
    result = [counter() for _ in range(4)]
    assert result == expected, (
        f"[counter() for _ in range(4)] dla counter = {call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_make_counter_counters_are_independent():
    first = make_counter()
    second = make_counter()
    check_function(first, "make_counter()")
    first()
    first()
    result = second()
    assert result == 1, f"second() po dwóch wywołaniach first() powinno zwrócić 1, a zwróciło {result!r}"
    result = first()
    assert result == 3, f"trzecie wywołanie first() powinno zwrócić 3, a zwróciło {result!r}"


@pytest.mark.parametrize(("start", "step"), [("1", 1), (1.5, 1), (None, 1), (True, 1), (0, None), (0, 0.5)])
def test_make_counter_rejects_non_int(start, step):
    # Błąd ma polecieć już przy tworzeniu licznika.
    with pytest.raises(TypeError):
        make_counter(start, step)


def test_make_counter_rejects_zero_step():
    with pytest.raises(ValueError):
        make_counter(5, 0)


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ([10, 20, 60], [10.0, 15.0, 30.0]),
        ([2.5, -2.5, 3, 7], [2.5, 0.0, 1.0, 2.5]),
        ([5], [5.0]),
    ],
)
def test_make_running_average(values, expected):
    add = make_running_average()
    check_function(add, "make_running_average()")
    result = [add(value) for value in values]
    assert result == pytest.approx(expected), (
        f"[add(value) for value in {values!r}] powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_make_running_average_instances_are_independent():
    first = make_running_average()
    second = make_running_average()
    check_function(first, "make_running_average()")
    first(10)
    result = second(100)
    assert result == pytest.approx(100.0), f"second(100) powinno zwrócić 100.0, a zwróciło {result!r}"
    result = first(20)
    assert result == pytest.approx(15.0), f"first(20) po first(10) powinno zwrócić 15.0, a zwróciło {result!r}"


@pytest.mark.parametrize("value", ["20", None, True, [20]])
def test_make_running_average_rejects_non_numbers_and_keeps_state(value):
    add = make_running_average()
    check_function(add, "make_running_average()")
    add(10)
    with pytest.raises(TypeError):
        add(value)
    result = add(20)  # zły argument nie może zmienić stanu
    assert result == pytest.approx(15.0), (
        f"add(20) po add(10) i nieudanym add({value!r}) powinno zwrócić 15.0, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("n", "argument", "expected"),
    [
        (4, 10, [0, 10, 20, 30]),
        (6, 2.5, [0.0, 2.5, 5.0, 7.5, 10.0, 12.5]),
        (1, 10, [0]),
        (0, 10, []),  # zero funkcji — pusta lista
    ],
)
def test_make_multipliers(n, argument, expected):
    functions = make_multipliers(n)
    assert isinstance(functions, list), f"make_multipliers({n}) powinno zwrócić listę, a zwróciło {functions!r}"
    result = [function(argument) for function in functions]
    assert result == pytest.approx(expected), (
        f"[f({argument!r}) for f in make_multipliers({n})] powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("n", [-1, -10])
def test_make_multipliers_rejects_negative(n):
    with pytest.raises(ValueError):
        make_multipliers(n)


@pytest.mark.parametrize("n", [2.0, "3", None, True])
def test_make_multipliers_rejects_non_int(n):
    with pytest.raises(TypeError):
        make_multipliers(n)


def check_history(result, call):
    assert isinstance(result, tuple) and len(result) == 2, (
        f"{call} powinno zwrócić krotkę dwóch funkcji (add, get), a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("limit", "items", "expected"),
    [
        (3, ["a", "b", "c", "d", "e"], ["c", "d", "e"]),  # najstarsze wypadają
        (3, ["a", "b"], ["a", "b"]),  # poniżej limitu — wszystko zostaje
        (1, [1, 2], [2]),
        (5, [], []),  # nic nie dodano
    ],
)
def test_make_history(limit, items, expected):
    history = make_history(limit)
    check_history(history, f"make_history({limit})")
    add, get = history
    for item in items:
        add(item)
    result = get()
    assert result == expected, (
        f"get() po dodaniu {items!r} do make_history({limit}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_make_history_get_returns_copy():
    history = make_history(3)
    check_history(history, "make_history(3)")
    add, get = history
    add("a")
    snapshot = get()
    snapshot.append("zmiana z zewnątrz")
    add("b")
    result = get()
    assert result == ["a", "b"], (
        f"get() po add('a'), zmianie wcześniejszej kopii i add('b') powinno zwrócić ['a', 'b'], a zwróciło {result!r}"
    )


def test_make_history_instances_are_independent():
    first = make_history(2)
    second = make_history(2)
    check_history(first, "make_history(2)")
    first[0]("x")
    result = second[1]()
    assert result == [], (
        f"get() drugiej historii (nic do niej nie dodano) powinno zwrócić [], a zwróciło {result!r}"
    )


@pytest.mark.parametrize("limit", [0, -2])
def test_make_history_rejects_too_small_limit(limit):
    with pytest.raises(ValueError):
        make_history(limit)


@pytest.mark.parametrize("limit", ["3", None, 2.5, True])
def test_make_history_rejects_non_int_limit(limit):
    with pytest.raises(TypeError):
        make_history(limit)
