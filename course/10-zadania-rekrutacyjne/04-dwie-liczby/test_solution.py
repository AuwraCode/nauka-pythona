import pytest

from solution import count_pairs, two_sum

# Testy z @pytest.mark.public to jawne przykłady z treści zadania — w Livecodingu można je
# uruchamiać w trakcie. Pozostałe (ukryte) sprawdza dopiero zatwierdzenie.


@pytest.mark.public
@pytest.mark.parametrize(
    ("numbers", "target", "expected"),
    [([2, 7, 11, 15], 9, (0, 1)), ([3, 2, 4], 6, (1, 2)), ([3, 3], 6, (0, 1)), ([1, 2, 3], 7, None)],
)
def test_example_two_sum(numbers, target, expected):
    result = two_sum(numbers, target)
    assert result == expected, f"two_sum({numbers!r}, {target!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.public
@pytest.mark.parametrize(("numbers", "target", "expected"), [([1, 3, 2, 4], 5, (1, 2)), ([2, 2, 5], 7, (0, 2))])
def test_example_two_sum_several_pairs(numbers, target, expected):
    result = two_sum(numbers, target)
    assert result == expected, f"two_sum({numbers!r}, {target!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.public
@pytest.mark.parametrize(("numbers", "target", "expected"), [([1, 5, 7, -1, 5], 6, 3), ([1, 1, 1, 1], 2, 6)])
def test_example_count_pairs(numbers, target, expected):
    result = count_pairs(numbers, target)
    assert result == expected, (
        f"count_pairs({numbers!r}, {target!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("numbers", "target", "expected"),
    [
        ([], 5, None),
        ([5], 10, None),  # jednego elementu nie można użyć dwa razy
        ([5], 5, None),
        ([3, 4], 6, None),
        ([-1, 0, 1], 0, (0, 2)),  # liczby ujemne i zero
        ([-3, 4, 3, 90], 0, (0, 2)),
        ([0, 4, 3, 0], 0, (0, 3)),
        ([5, 1, 5], 10, (0, 2)),
        ([1, 2, 3, 4, 5], 9, (3, 4)),
        ([1, 2, 3, 4, 5], 3, (0, 1)),
        ([4, 1, 3, 3, 1], 4, (1, 2)),  # kilka par — najmniejsze j
    ],
)
def test_two_sum(numbers, target, expected):
    result = two_sum(numbers, target)
    assert result == expected, f"two_sum({numbers!r}, {target!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("numbers", "target", "expected"),
    [
        (list(range(1000)), 1997, (998, 999)),
        (list(range(1000)), 1000, (499, 501)),  # pierwsza para, która się kończy: 499 + 501
        (list(range(0, 2000, 2)), 1, None),  # same liczby parzyste, a suma nieparzysta
    ],
)
def test_two_sum_long_list(numbers, target, expected):
    result = two_sum(numbers, target)
    assert result == expected, (
        f"two_sum(<lista {len(numbers)} liczb od {numbers[0]} do {numbers[-1]}>, {target!r}) "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("numbers", "target", "expected"),
    [
        ([], 5, 0),
        ([3], 6, 0),
        ([3, 3], 6, 1),
        ([3, 3, 3], 6, 3),
        ([0, 0, 0], 0, 3),
        ([-2, 2, -2, 2], 0, 4),
        ([1, 2, 3, 4, 5], 6, 2),
        ([1, 2, 3], 10, 0),
        ([5, 5, 5, 5, 5], 10, 10),
    ],
)
def test_count_pairs(numbers, target, expected):
    result = count_pairs(numbers, target)
    assert result == expected, (
        f"count_pairs({numbers!r}, {target!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("numbers", "target", "expected", "label"),
    [
        (list(range(1000)), 999, 500, "list(range(1000))"),
        ([7] * 300, 14, 44850, "[7] * 300"),  # każda z 300 · 299 / 2 par
    ],
)
def test_count_pairs_long_list(numbers, target, expected, label):
    result = count_pairs(numbers, target)
    assert result == expected, f"count_pairs({label}, {target!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("numbers", "target"),
    [(None, 5), ("123", 5), ([1, 2], "3"), ([1, 2], None), ([1, "2"], 3), ([None, 1], 1)],
)
def test_both_functions_reject_wrong_types(numbers, target):
    with pytest.raises(TypeError):
        two_sum(numbers, target)
    with pytest.raises(TypeError):
        count_pairs(numbers, target)
