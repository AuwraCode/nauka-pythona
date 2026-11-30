import pytest

from solution import bounding_box, distance, path_length


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        ((0, 0), (3, 4), 5.0),
        ((3, 4), (0, 0), 5.0),  # kolejność punktów nie ma znaczenia
        ((1, 1), (1, 1), 0.0),  # ten sam punkt
        ((-1, -1), (2, 3), 5.0),  # współrzędne ujemne
        ((0, 0), (-6, 8), 10.0),
        ((0, 0), (1, 1), 1.4142135623730951),  # pierwiastek z 2
        ((0.5, 0), (0.5, 2.5), 2.5),  # floaty
    ],
)
def test_distance(a, b, expected):
    call = f"distance({a!r}, {b!r})"
    result = distance(a, b)
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("a", "b"),
    [
        ([0, 0], (3, 4)),  # lista zamiast krotki
        ((0, 0), [3, 4]),
        (None, (3, 4)),
        ((0, 0), "34"),
    ],
)
def test_distance_rejects_non_tuple_points(a, b):
    with pytest.raises(TypeError):
        distance(a, b)


@pytest.mark.parametrize(
    ("a", "b"),
    [
        ((0, 0, 0), (1, 1)),  # trzy współrzędne
        ((1, 2), (1,)),  # jedna współrzędna
        ((), (0, 0)),  # pusta krotka
    ],
)
def test_distance_rejects_wrong_number_of_coordinates(a, b):
    with pytest.raises(ValueError):
        distance(a, b)


@pytest.mark.parametrize(
    ("points", "expected"),
    [
        ([(0, 0), (3, 4), (3, 0)], 9.0),  # 5 + 4
        ([(0, 0), (3, 4)], 5.0),
        ([(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)], 4.0),  # obwód kwadratu, trasa wraca do startu
        ([(0, 0), (1, 1), (2, 2)], 2.8284271247461903),  # 2 · pierwiastek z 2
        ([(0, 0), (0, 0)], 0.0),  # dwa razy ten sam punkt
        ([(2, 2)], 0.0),  # jeden punkt — brak odcinków
        ([], 0.0),  # pusta trasa
    ],
)
def test_path_length(points, expected):
    call = f"path_length({points!r})"
    result = path_length(points)
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    "points",
    [
        None,
        "abc",
        ((0, 0), (1, 1)),  # krotka punktów zamiast listy
        [(0, 0), [3, 4]],  # punkt jako lista — distance zgłosi TypeError
    ],
)
def test_path_length_rejects_wrong_types(points):
    with pytest.raises(TypeError):
        path_length(points)


def test_path_length_rejects_point_with_three_coordinates():
    with pytest.raises(ValueError):
        path_length([(0, 0), (1, 2, 3)])


@pytest.mark.parametrize(
    ("points", "expected"),
    [
        ([(1, 5), (4, 2), (3, 8)], ((1, 2), (4, 8))),
        ([(2, 3)], ((2, 3), (2, 3))),  # jeden punkt
        ([(-1, -5), (3, 0), (0, 2)], ((-1, -5), (3, 2))),  # współrzędne ujemne
        ([(0, 0), (0, 5), (0, 2)], ((0, 0), (0, 5))),  # punkty na jednej linii
        ([(5, 5), (5, 5)], ((5, 5), (5, 5))),  # powtórzony punkt
        ([(1.5, 2.5), (0.5, 3.5)], ((0.5, 2.5), (1.5, 3.5))),  # floaty
    ],
)
def test_bounding_box(points, expected):
    call = f"bounding_box({points!r})"
    result = bounding_box(points)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_bounding_box_leaves_input_unchanged():
    points = [(1, 5), (4, 2), (3, 8)]
    bounding_box(points)
    assert points == [(1, 5), (4, 2), (3, 8)], (
        f"bounding_box([(1, 5), (4, 2), (3, 8)]) nie może zmieniać listy wejściowej, a zmieniło ją na {points!r}"
    )


def test_bounding_box_rejects_empty_list():
    with pytest.raises(ValueError):
        bounding_box([])


@pytest.mark.parametrize("points", [None, "ab"])
def test_bounding_box_rejects_non_list(points):
    with pytest.raises(TypeError):
        bounding_box(points)
