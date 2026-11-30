import pytest

from solution import move_zeros


@pytest.mark.parametrize(
    ("numbers", "expected"),
    [
        ([0, 4, 0, 0, 7, 2], [4, 7, 2, 0, 0, 0]),
        ([5, 0, -3, 0, 8], [5, -3, 8, 0, 0]),  # liczby ujemne
        ([0, 3, 0, 1], [3, 1, 0, 0]),  # kolejność zostaje — to nie sortowanie
        ([0, 0, 1], [1, 0, 0]),  # zera na początku
        ([2, 0, 2, 0, 2], [2, 2, 2, 0, 0]),  # powtórzenia
        ([10, 0, 100, 0, -1000], [10, 100, -1000, 0, 0]),  # 10 i 100 to nie zera
        ([3, 1, 0, 0], [3, 1, 0, 0]),  # zera już są na końcu
        ([1, 2, 3], [1, 2, 3]),  # bez zer
        ([0, 0, 0], [0, 0, 0]),  # same zera
        ([7], [7]),
        ([0], [0]),
        ([], []),
    ],
)
def test_move_zeros(numbers, expected):
    call = f"move_zeros({numbers!r})"
    items = numbers.copy()  # świeża kopia — funkcja ma zmienić listę, którą dostanie
    result = move_zeros(items)
    assert result is None, f"{call} powinno zwrócić None, a zwróciło {result!r}"
    assert items == expected, (
        f"po {call} lista powinna wyglądać tak: {expected!r}, a wygląda tak: {items!r}"
    )
