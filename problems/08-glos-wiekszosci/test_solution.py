import pytest

from solution import majority


@pytest.mark.parametrize(
    ("votes", "expected"),
    [
        (["pizza", "ramen", "pizza", "pizza"], "pizza"),  # 3 z 4
        (["ramen", "sushi", "sushi"], "sushi"),  # zwycięzca nie musi być pierwszy
        (["sushi", "pizza", "pizza", "sushi", "sushi", "pizza", "sushi"], "sushi"),  # 4 z 7
        ([3, 1, 3], 3),
        ([7, 7, 3, 7, 3, 7], 7),  # 4 z 6
        (["kebab", "kebab"], "kebab"),
        (["sushi"], "sushi"),  # jeden głos to już ponad połowa
        (["pizza", "sushi", "pizza", "sushi"], None),  # dokładnie połowa to za mało
        ([7, 3, 7, 3, 7, 3], None),
        (["tacos", "ramen"], None),
        ([2, 2, 5, 7, 9], None),  # najczęstszy, ale 2 z 5 to nie ponad połowa
        (["pizza", "pizza", "sushi", "sushi", "ramen"], None),  # remis najczęstszych
        ([], None),  # nikt nie głosował
    ],
)
def test_majority(votes, expected):
    call = f"majority({votes!r})"
    result = majority(votes)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
