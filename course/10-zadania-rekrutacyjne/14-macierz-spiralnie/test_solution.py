import pytest

from solution import spiral_matrix, spiral_order

# Testy z @pytest.mark.public to jawne przykłady z treści zadania — w Livecodingu można je
# uruchamiać w trakcie. Pozostałe (ukryte) sprawdza dopiero zatwierdzenie.


@pytest.mark.public
@pytest.mark.parametrize(
    ("matrix", "expected"),
    [
        ([[1, 2, 3], [4, 5, 6], [7, 8, 9]], [1, 2, 3, 6, 9, 8, 7, 4, 5]),
        ([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]], [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]),
    ],
)
def test_example_spiral_order(matrix, expected):
    result = spiral_order(matrix)
    assert result == expected, f"spiral_order({matrix!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.public
def test_example_spiral_matrix():
    expected = [[1, 2, 3], [8, 9, 4], [7, 6, 5]]
    result = spiral_matrix(3)
    assert result == expected, f"spiral_matrix(3) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("matrix", "expected"),
    [
        ([[1, 2, 3]], [1, 2, 3]),  # jeden wiersz
        ([[1], [2], [3]], [1, 2, 3]),  # jedna kolumna
        ([], []),
        ([[], []], []),  # puste wiersze
        ([[]], []),
        ([[7]], [7]),
        ([[1, 2], [3, 4]], [1, 2, 4, 3]),
        ([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16]], [1, 2, 3, 4, 8, 12, 16, 15, 14, 13, 9, 5, 6, 7, 11, 10]),
        ([[1, 2, 3], [4, 5, 6], [7, 8, 9], [10, 11, 12]], [1, 2, 3, 6, 9, 12, 11, 10, 7, 4, 5, 8]),  # więcej wierszy niż kolumn
        ([[1, 2, 3], [4, 5, 6]], [1, 2, 3, 6, 5, 4]),
        ([[1, 2], [3, 4], [5, 6]], [1, 2, 4, 6, 5, 3]),
        ([["a", "b"], ["c", "d"]], ["a", "b", "d", "c"]),  # elementy nie muszą być liczbami
    ],
)
def test_spiral_order(matrix, expected):
    result = spiral_order(matrix)
    assert result == expected, f"spiral_order({matrix!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_spiral_order_5_by_6():
    matrix = [[row * 6 + col for col in range(6)] for row in range(5)]  # wiersze 0–5, 6–11, …, 24–29
    expected = [0, 1, 2, 3, 4, 5, 11, 17, 23, 29, 28, 27, 26, 25, 24, 18, 12, 6, 7, 8, 9, 10, 16, 22, 21, 20, 19, 13, 14, 15]
    result = spiral_order(matrix)
    assert result == expected, f"spiral_order({matrix!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_spiral_order_does_not_change_input():
    matrix = [[1, 2], [3, 4]]
    expected = [[1, 2], [3, 4]]
    spiral_order(matrix)
    result = matrix
    assert result == expected, (
        f"matrix po wywołaniu spiral_order(matrix) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("matrix", [[[1, 2], [3]], [[1], [2, 3]], [[], [1]]])
def test_spiral_order_rejects_ragged_rows(matrix):
    with pytest.raises(ValueError):
        spiral_order(matrix)


@pytest.mark.parametrize("matrix", [None, "abc", [1, 2, 3], [[1, 2], (3, 4)], ([1, 2],)])
def test_spiral_order_rejects_wrong_types(matrix):
    with pytest.raises(TypeError):
        spiral_order(matrix)


@pytest.mark.parametrize(
    ("n", "expected"),
    [
        (0, []),
        (1, [[1]]),
        (2, [[1, 2], [4, 3]]),
        (4, [[1, 2, 3, 4], [12, 13, 14, 5], [11, 16, 15, 6], [10, 9, 8, 7]]),
        (5, [[1, 2, 3, 4, 5], [16, 17, 18, 19, 6], [15, 24, 25, 20, 7], [14, 23, 22, 21, 8], [13, 12, 11, 10, 9]]),
    ],
)
def test_spiral_matrix(n, expected):
    result = spiral_matrix(n)
    assert result == expected, f"spiral_matrix({n!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("n", [1, 2, 5, 10, 30])
def test_reading_spiral_matrix_gives_consecutive_numbers(n):
    expected = list(range(1, n * n + 1))
    result = spiral_order(spiral_matrix(n))
    assert result == expected, (
        f"spiral_order(spiral_matrix({n!r})) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_spiral_matrix_rejects_negative_size():
    with pytest.raises(ValueError):
        spiral_matrix(-1)


@pytest.mark.parametrize("n", ["3", 2.5, None])
def test_spiral_matrix_rejects_non_integer(n):
    with pytest.raises(TypeError):
        spiral_matrix(n)
