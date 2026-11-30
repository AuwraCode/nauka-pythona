import pytest

from solution import subsets


@pytest.mark.parametrize(
    ("items", "expected"),
    [
        ([], [[]]),  # pusta lista ma jeden podzbiór — pusty
        ([7], [[], [7]]),
        (["x", "y"], [[], ["x"], ["y"], ["x", "y"]]),
        (
            ["ser", "oliwki", "szynka"],
            [
                [],
                ["ser"],
                ["oliwki"],
                ["szynka"],
                ["ser", "oliwki"],
                ["ser", "szynka"],
                ["oliwki", "szynka"],
                ["ser", "oliwki", "szynka"],
            ],
        ),
        # Kolejność wyznaczają pozycje w items, a nie wartości.
        ([3, 1, 2], [[], [3], [1], [2], [3, 1], [3, 2], [1, 2], [3, 1, 2]]),
        # Powtórzone wartości to różne pozycje — podzbiory mogą wyglądać tak samo.
        (["a", "a"], [[], ["a"], ["a"], ["a", "a"]]),
        ([1, 2, 1], [[], [1], [2], [1], [1, 2], [1, 1], [2, 1], [1, 2, 1]]),
        (
            [0, 1, 2, 3],
            [
                [],
                [0],
                [1],
                [2],
                [3],
                [0, 1],
                [0, 2],
                [0, 3],
                [1, 2],
                [1, 3],
                [2, 3],
                [0, 1, 2],
                [0, 1, 3],
                [0, 2, 3],
                [1, 2, 3],
                [0, 1, 2, 3],
            ],
        ),
        ([[1], [2]], [[], [[1]], [[2]], [[1], [2]]]),  # elementy same są listami
        ([None, 0], [[], [None], [0], [None, 0]]),  # None i 0 to też zwykłe elementy
    ],
)
def test_subsets(items, expected):
    call = f"subsets({items!r})"
    result = subsets(list(items))  # kopia — dane testu zostają nietknięte
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
