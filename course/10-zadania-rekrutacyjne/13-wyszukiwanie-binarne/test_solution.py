import pytest

from solution import binary_search, count_occurrences, insert_position

# Testy z @pytest.mark.public to jawne przykłady z treści zadania — w Livecodingu można je
# uruchamiać w trakcie. Pozostałe (ukryte) sprawdza dopiero zatwierdzenie.

BIG = list(range(0, 20000, 2))  # 10 000 liczb parzystych
BLOCKS = [0] * 500 + [1] * 500 + [2] * 500  # trzy bloki po 500 powtórzeń


@pytest.mark.public
@pytest.mark.parametrize(
    ("items", "target", "expected"),
    [([1, 3, 5, 7, 9], 7, 3), ([1, 3, 5, 7, 9], 4, -1), ([1, 2, 2, 2, 3], 2, 1)],
)
def test_example_binary_search(items, target, expected):
    result = binary_search(items, target)
    assert result == expected, (
        f"binary_search({items!r}, {target!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.public
@pytest.mark.parametrize(
    ("items", "target", "expected"),
    [([1, 3, 5, 7], 4, 2), ([1, 3, 5, 7], 0, 0), ([1, 3, 5, 7], 8, 4), ([1, 2, 2, 3], 2, 1)],
)
def test_example_insert_position(items, target, expected):
    result = insert_position(items, target)
    assert result == expected, (
        f"insert_position({items!r}, {target!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.public
@pytest.mark.parametrize(("items", "target", "expected"), [([1, 2, 2, 2, 3], 2, 3), ([1, 3], 2, 0)])
def test_example_count_occurrences(items, target, expected):
    result = count_occurrences(items, target)
    assert result == expected, (
        f"count_occurrences({items!r}, {target!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("items", "target", "expected"),
    [
        ([], 5, -1),
        ([4], 4, 0),
        ([4], 3, -1),
        ([1, 3, 5, 7, 9], 1, 0),  # pierwszy element
        ([1, 3, 5, 7, 9], 9, 4),  # ostatni element
        ([1, 3, 5, 7, 9], 0, -1),  # mniejszy od wszystkich
        ([1, 3, 5, 7, 9], 10, -1),  # większy od wszystkich
        ([5, 5, 5, 5], 5, 0),
        ([1, 1, 2, 2, 2, 2, 3], 2, 2),
        ([-10, -3, 0, 2], -3, 1),
        (["ala", "basia", "kasia", "ola"], "kasia", 2),  # napisy też da się porównywać
        (["ala", "basia", "kasia", "ola"], "ewa", -1),
    ],
)
def test_binary_search(items, target, expected):
    result = binary_search(items, target)
    assert result == expected, (
        f"binary_search({items!r}, {target!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("items", "target", "expected"),
    [
        ([], 5, 0),
        ([4], 4, 0),
        ([4], 5, 1),
        ([1, 3, 5, 7, 9], 7, 3),
        ([1, 3, 5, 7, 9], 10, 5),
        ([5, 5, 5, 5], 5, 0),  # przed wszystkimi wystąpieniami
        ([1, 1, 2, 2, 2, 2, 3], 3, 6),
        ([1.5, 2.5], 2, 1),
        (["ala", "basia", "kasia", "ola"], "ewa", 2),
    ],
)
def test_insert_position(items, target, expected):
    result = insert_position(items, target)
    assert result == expected, (
        f"insert_position({items!r}, {target!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("items", "target", "expected"),
    [
        ([], 5, 0),
        ([4], 4, 1),
        ([5, 5, 5, 5], 5, 4),
        ([1, 1, 2, 2, 2, 2, 3], 1, 2),
        ([1, 1, 2, 2, 2, 2, 3], 2, 4),
        ([1, 1, 2, 2, 2, 2, 3], 3, 1),
        ([1, 3, 5, 7, 9], 0, 0),
        ([1, 3, 5, 7, 9], 10, 0),
    ],
)
def test_count_occurrences(items, target, expected):
    result = count_occurrences(items, target)
    assert result == expected, (
        f"count_occurrences({items!r}, {target!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("target", "search", "position", "count"),
    [(0, 0, 0, 1), (19998, 9999, 9999, 1), (12346, 6173, 6173, 1), (12345, -1, 6173, 0), (-1, -1, 0, 0), (20000, -1, 10000, 0)],
)
def test_big_list(target, search, position, count):
    label = "BIG"  # list(range(0, 20000, 2))
    for function, expected in ((binary_search, search), (insert_position, position), (count_occurrences, count)):
        result = function(BIG, target)
        assert result == expected, (
            f"{function.__name__}({label}, {target!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
        )


@pytest.mark.parametrize(
    ("target", "search", "position", "count"),
    [(0, 0, 0, 500), (1, 500, 500, 500), (2, 1000, 1000, 500), (3, -1, 1500, 0), (-1, -1, 0, 0)],
)
def test_long_blocks_of_duplicates(target, search, position, count):
    label = "BLOCKS"  # [0] * 500 + [1] * 500 + [2] * 500
    for function, expected in ((binary_search, search), (insert_position, position), (count_occurrences, count)):
        result = function(BLOCKS, target)
        assert result == expected, (
            f"{function.__name__}({label}, {target!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
        )


@pytest.mark.parametrize("items", [None, "abc", (1, 2, 3)])
def test_all_functions_reject_non_list(items):
    with pytest.raises(TypeError):
        binary_search(items, 1)
    with pytest.raises(TypeError):
        insert_position(items, 1)
    with pytest.raises(TypeError):
        count_occurrences(items, 1)
