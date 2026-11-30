import pytest

from solution import merge_sorted


@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [
        ([1, 4, 9], [2, 3, 10, 12], [1, 2, 3, 4, 9, 10, 12]),
        ([1, 3, 5, 7], [2, 4, 6, 8], [1, 2, 3, 4, 5, 6, 7, 8]),  # na przemian
        ([2, 5, 5], [5, 7], [2, 5, 5, 5, 7]),  # powtórzenia zostają
        ([5, 5, 5], [5, 5], [5, 5, 5, 5, 5]),
        ([0], [0], [0, 0]),
        ([-8, 0], [-5, -3, 4], [-8, -5, -3, 0, 4]),  # liczby ujemne
        ([-3, -3, 2], [-7, -3, 11], [-7, -3, -3, -3, 2, 11]),
        ([1, 2, 3], [7, 8, 9], [1, 2, 3, 7, 8, 9]),  # left kończy się pierwsza
        ([10, 20], [1, 2, 3], [1, 2, 3, 10, 20]),  # right kończy się pierwsza
        ([], [6, 8], [6, 8]),
        ([3], [], [3]),
        ([], [], []),
    ],
)
def test_merge_sorted(left, right, expected):
    call = f"merge_sorted({left!r}, {right!r})"
    result = merge_sorted(left, right)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_merge_sorted_leaves_inputs_unchanged():
    left = [1, 5, 9]
    right = [2, 3, 3]
    call = f"merge_sorted({left!r}, {right!r})"
    merge_sorted(left, right)
    assert left == [1, 5, 9], f"{call} nie może zmieniać list wejściowych, a left wygląda teraz tak: {left!r}"
    assert right == [2, 3, 3], f"{call} nie może zmieniać list wejściowych, a right wygląda teraz tak: {right!r}"


@pytest.mark.parametrize(("left", "right"), [([], [4, 8]), ([4, 8], [])])
def test_merge_sorted_returns_new_list(left, right):
    call = f"merge_sorted({left!r}, {right!r})"
    expected = [4, 8]
    result = merge_sorted(left, right)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
    assert result is not left and result is not right, (
        f"{call} powinno zwrócić nową listę, a zwróciło jedną z list, które dostało"
    )
