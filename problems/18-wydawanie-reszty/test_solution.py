import pytest

from solution import count_change, min_coins

POLISH = [1, 2, 5, 10, 20, 50, 100, 200, 500]  # polskie monety w groszach

# (kwota, nominały, najmniej monet, liczba sposobów)
CASES = [
    (8, [1, 4, 6], 2, 4),  # zachłannie 6 + 1 + 1, a lepiej 4 + 4
    (7, [2, 4], None, 0),
    (0, [3], 0, 1),
    (0, [1, 2, 5], 0, 1),
    (3, [5], None, 0),  # moneta większa od kwoty
    (1, [1], 1, 1),
    (4, [1], 4, 1),
    (11, [5, 2], 4, 1),  # nominały nieposortowane
    (12, [9, 6, 1], 2, 4),  # zachłannie 9 + 1 + 1 + 1, a lepiej 6 + 6
    (12, [3, 4], 3, 2),
    (23, [7, 5], None, 0),
    (24, [7, 5], 4, 1),
    (10, [1, 2, 5], 2, 10),
    (10, [5, 2, 1], 2, 10),  # kolejność nominałów nie zmienia wyniku
    (99, [1, 2, 5, 10, 20, 50], 6, 4366),
    (100, [1, 2, 5, 10, 20, 50, 100], 1, 4563),
    (388, POLISH, 8, 1677713),
    (500, POLISH, 1, 6295435),
]


@pytest.mark.parametrize(("amount", "coins", "expected"), [(a, c, fewest) for a, c, fewest, _ in CASES])
def test_min_coins(amount, coins, expected):
    call = f"min_coins({amount!r}, {coins!r})"
    result = min_coins(amount, list(coins))  # kopia — dane testu zostają nietknięte
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(("amount", "coins", "expected"), [(a, c, ways) for a, c, _, ways in CASES])
def test_count_change(amount, coins, expected):
    call = f"count_change({amount!r}, {coins!r})"
    result = count_change(amount, list(coins))
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
