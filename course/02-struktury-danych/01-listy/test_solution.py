import pytest

from solution import chunk, move_item, remove_all, rotate


@pytest.mark.parametrize(
    ("items", "k", "expected"),
    [
        ([1, 2, 3, 4, 5], 2, [3, 4, 5, 1, 2]),
        ([1, 2, 3, 4, 5], 1, [2, 3, 4, 5, 1]),
        ([1, 2, 3, 4, 5], 0, [1, 2, 3, 4, 5]),  # bez przesunięcia
        ([1, 2, 3, 4, 5], 5, [1, 2, 3, 4, 5]),  # pełny obrót
        ([1, 2, 3], 4, [2, 3, 1]),  # k większe od długości liczy się „w kółko”
        ([1, 2, 3, 4, 5], -1, [5, 1, 2, 3, 4]),  # ujemne k przesuwa w prawo
        (["a", "b"], 7, ["b", "a"]),
        ([42], 3, [42]),  # jeden element
        ([], 2, []),  # pusta lista
    ],
)
def test_rotate(items, k, expected):
    call = f"rotate({items!r}, {k!r})"
    result = rotate(items, k)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_rotate_leaves_input_unchanged():
    items = [1, 2, 3, 4, 5]
    rotate(items, 2)
    assert items == [1, 2, 3, 4, 5], (
        f"rotate([1, 2, 3, 4, 5], 2) nie może zmieniać listy wejściowej, a zmieniło ją na {items!r}"
    )


def test_rotate_returns_new_list():
    items = [1, 2, 3]
    expected = [1, 2, 3]
    result = rotate(items, 0)
    assert result == expected, f"rotate([1, 2, 3], 0) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    assert result is not items, "rotate([1, 2, 3], 0) powinno zwrócić nową listę, a zwróciło tę samą, którą dostało"


@pytest.mark.parametrize("items", ["abc", None])
def test_rotate_rejects_non_list(items):
    with pytest.raises(TypeError):
        rotate(items, 1)


@pytest.mark.parametrize("k", ["1", 1.5, None])
def test_rotate_rejects_non_int_k(k):
    with pytest.raises(TypeError):
        rotate([1, 2, 3], k)


@pytest.mark.parametrize(
    ("items", "size", "expected"),
    [
        ([1, 2, 3, 4, 5], 2, [[1, 2], [3, 4], [5]]),
        ([1, 2, 3, 4, 5, 6], 3, [[1, 2, 3], [4, 5, 6]]),  # równe kawałki
        ([1, 2, 3], 1, [[1], [2], [3]]),
        ([1, 2, 3], 3, [[1, 2, 3]]),  # size równe długości listy
        ([1, 2, 3], 5, [[1, 2, 3]]),  # size większe od długości listy
        (["a", "b", "c", "d"], 3, [["a", "b", "c"], ["d"]]),
        ([], 3, []),  # pusta lista
    ],
)
def test_chunk(items, size, expected):
    call = f"chunk({items!r}, {size!r})"
    result = chunk(items, size)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_chunk_leaves_input_unchanged():
    items = [1, 2, 3, 4, 5]
    chunk(items, 2)
    assert items == [1, 2, 3, 4, 5], (
        f"chunk([1, 2, 3, 4, 5], 2) nie może zmieniać listy wejściowej, a zmieniło ją na {items!r}"
    )


@pytest.mark.parametrize("size", [0, -2])
def test_chunk_rejects_size_below_one(size):
    with pytest.raises(ValueError):
        chunk([1, 2, 3], size)


@pytest.mark.parametrize(("items", "size"), [("abcd", 2), (None, 2), ([1, 2, 3], 2.0), ([1, 2, 3], None)])
def test_chunk_rejects_wrong_types(items, size):
    with pytest.raises(TypeError):
        chunk(items, size)


@pytest.mark.parametrize(
    ("items", "source", "target", "expected"),
    [
        (["a", "b", "c", "d"], 0, 2, ["b", "c", "a", "d"]),
        (["a", "b", "c", "d"], 3, 0, ["d", "a", "b", "c"]),
        (["a", "b", "c", "d"], 0, 3, ["b", "c", "d", "a"]),  # na sam koniec
        (["a", "b", "c", "d"], 2, 1, ["a", "c", "b", "d"]),
        (["a", "b", "c"], 1, 1, ["a", "b", "c"]),  # source == target
        ([5], 0, 0, [5]),  # jeden element
    ],
)
def test_move_item(items, source, target, expected):
    call = f"move_item({items!r}, {source!r}, {target!r})"
    result = move_item(items, source, target)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_move_item_leaves_input_unchanged():
    items = ["a", "b", "c", "d"]
    move_item(items, 0, 2)
    assert items == ["a", "b", "c", "d"], (
        f"move_item(['a', 'b', 'c', 'd'], 0, 2) nie może zmieniać listy wejściowej, a zmieniło ją na {items!r}"
    )


@pytest.mark.parametrize(
    ("items", "source", "target"),
    [
        (["a", "b", "c"], 3, 0),  # source poza listą
        (["a", "b", "c"], 0, 3),  # target poza listą — insert() sam by tego nie zgłosił
        (["a", "b", "c"], -1, 0),  # ujemne indeksy są niedozwolone
        (["a", "b", "c"], 0, -1),
        ([], 0, 0),  # w pustej liście nie ma żadnego poprawnego indeksu
    ],
)
def test_move_item_rejects_index_out_of_range(items, source, target):
    with pytest.raises(IndexError):
        move_item(items, source, target)


@pytest.mark.parametrize("items", ["abc", None])
def test_move_item_rejects_non_list(items):
    with pytest.raises(TypeError):
        move_item(items, 0, 1)


@pytest.mark.parametrize(
    ("items", "value", "expected_count", "expected_items"),
    [
        ([1, 2, 1, 3, 1], 1, 3, [2, 3]),
        (["a", "b", "a"], "a", 2, ["b"]),
        ([1, 1, 2, 2, 1, 1], 1, 4, [2, 2]),  # wystąpienia tuż obok siebie
        ([7, 7, 7], 7, 3, []),  # wszystko do usunięcia
        ([1, 2, 3], 4, 0, [1, 2, 3]),  # brak wartości — lista bez zmian
        ([1, "1", 1], "1", 1, [1, 1]),  # napis "1" to nie liczba 1
        ([None, 0, None], None, 2, [0]),  # None to też zwykła wartość
        ([], 1, 0, []),  # pusta lista
    ],
)
def test_remove_all(items, value, expected_count, expected_items):
    call = f"remove_all({items!r}, {value!r})"
    result = remove_all(items, value)
    assert result == expected_count, f"{call} powinno zwrócić {expected_count!r}, a zwróciło {result!r}"
    assert items == expected_items, (
        f"po {call} lista powinna wyglądać tak: {expected_items!r}, a wygląda tak: {items!r}"
    )


@pytest.mark.parametrize("items", ["aba", None])
def test_remove_all_rejects_non_list(items):
    with pytest.raises(TypeError):
        remove_all(items, "a")
