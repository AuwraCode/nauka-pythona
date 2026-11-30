import dataclasses

import pytest

from solution import Point, Route


def route_of(coords, name="Trasa"):
    """Trasa z punktów podanych jako krotki (x, y)."""
    return Route(name, [Point(x, y) for x, y in coords])


def points_text(coords):
    """Tekst listy punktów do komunikatów, np. "[Point(0, 0), Point(3, 4)]"."""
    return "[" + ", ".join(f"Point({x!r}, {y!r})" for x, y in coords) + "]"


def test_point_repr():
    result = repr(Point(1, 2))
    expected = "Point(x=1, y=2)"
    assert result == expected, f"repr(Point(1, 2)) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("first", "second", "expected"),
    [
        ((1, 2), (1, 2), True),
        ((1, 2), (2, 1), False),
        ((0, 0), (0, 0.5), False),
    ],
)
def test_point_equality(first, second, expected):
    result = Point(*first) == Point(*second)
    call = f"Point{first!r} == Point{second!r}"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(("x", "y"), [(0, 0), (-3, 4.5), (1.5, 2)])
def test_point_accepts_numbers(x, y):
    point = Point(x, y)
    result = (point.x, point.y)
    assert result == (x, y), f"p = Point({x!r}, {y!r}); (p.x, p.y) powinno zwrócić {(x, y)!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(("x", "y"), [("1", 2), (1, None), (True, 2), (1, [2])])
def test_point_rejects_non_numbers(x, y):
    with pytest.raises(TypeError):
        Point(x, y)


@pytest.mark.parametrize("field_name", ["x", "y"])
def test_point_is_frozen(field_name):
    point = Point(1, 2)
    with pytest.raises(dataclasses.FrozenInstanceError):
        setattr(point, field_name, 10)  # to samo co point.x = 10 (albo point.y = 10)
    result = repr(point)
    call = f"p = Point(1, 2); p.{field_name} = 10 → FrozenInstanceError; repr(p)"
    assert result == "Point(x=1, y=2)", f"{call} powinno zwrócić 'Point(x=1, y=2)', a zwróciło {result!r}"


def test_points_are_hashable():
    result = len({Point(1, 2), Point(1, 2), Point(2, 1)})
    call = "len({Point(1, 2), Point(1, 2), Point(2, 1)})"
    assert result == 2, f"{call} powinno zwrócić 2, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("start", "end", "expected"),
    [
        ((0, 0), (3, 4), 5.0),
        ((1, 1), (1, 1), 0.0),  # ten sam punkt
        ((-1, -1), (2, 3), 5.0),  # współrzędne ujemne
        ((0, 0), (1, 1), 1.4142135623730951),  # pierwiastek z 2
        ((2.5, 0), (0, 0), 2.5),
    ],
)
def test_distance_to(start, end, expected):
    result = Point(*start).distance_to(Point(*end))
    call = f"Point{start!r}.distance_to(Point{end!r})"
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("other", [(3, 4), None, "Point(3, 4)"])
def test_distance_to_rejects_non_point(other):
    with pytest.raises(TypeError):
        Point(0, 0).distance_to(other)


@pytest.mark.parametrize(
    ("dx", "dy", "expected"),
    [
        (3, -1, "Point(x=4, y=1)"),
        (0, 0, "Point(x=1, y=2)"),
        (-1, -2, "Point(x=0, y=0)"),
        (0.5, 0, "Point(x=1.5, y=2)"),
    ],
)
def test_moved_returns_new_point(dx, dy, expected):
    point = Point(1, 2)
    result = repr(point.moved(dx, dy))
    call = f"repr(Point(1, 2).moved({dx!r}, {dy!r}))"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
    result = repr(point)
    call = f"p = Point(1, 2); p.moved({dx!r}, {dy!r}); repr(p)"
    assert result == "Point(x=1, y=2)", f"{call} powinno zwrócić 'Point(x=1, y=2)', a zwróciło {result!r}"


def test_route_has_empty_points_by_default():
    result = repr(Route("Spacer"))
    expected = "Route(name='Spacer', points=[])"
    assert result == expected, f"repr(Route('Spacer')) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_routes_do_not_share_points():
    first = Route("A")
    second = Route("B")
    first.add(Point(0, 0))
    result = second.points
    call = "a = Route('A'); b = Route('B'); a.add(Point(0, 0)); b.points"
    assert result == [], f"{call} powinno zwrócić [], a zwróciło {result!r}"


def test_route_with_initial_points():
    result = repr(route_of([(0, 0), (3, 4)], name="Spacer"))
    expected = "Route(name='Spacer', points=[Point(x=0, y=0), Point(x=3, y=4)])"
    call = f"repr(Route('Spacer', {points_text([(0, 0), (3, 4)])}))"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("bad", [(3, 4), None, "A"])
def test_route_rejects_non_point_in_initial_list(bad):
    with pytest.raises(TypeError):
        Route("Spacer", [Point(0, 0), bad])


def test_add_appends_points_in_order():
    route = Route("Spacer")
    route.add(Point(0, 0))
    route.add(Point(3, 4))
    result = repr(route.points)
    expected = "[Point(x=0, y=0), Point(x=3, y=4)]"
    call = "r = Route('Spacer'); r.add(Point(0, 0)); r.add(Point(3, 4)); repr(r.points)"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("bad", [(3, 4), None, "Point(3, 4)"])
def test_add_rejects_non_point(bad):
    with pytest.raises(TypeError):
        Route("Spacer").add(bad)


@pytest.mark.parametrize(
    ("coords", "expected"),
    [
        ([], 0),  # pusta trasa
        ([(0, 0)], 0),  # jeden punkt — nie ma czego mierzyć
        ([(0, 0), (3, 4)], 5.0),
        ([(0, 0), (3, 4), (3, 0)], 9.0),
        ([(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)], 4.0),  # pętla wokół kwadratu
        ([(1, 1), (1, 1)], 0.0),
    ],
)
def test_route_length(coords, expected):
    result = route_of(coords).length()
    call = f"Route('Trasa', {points_text(coords)}).length()"
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_length_grows_after_add():
    route = Route("Spacer")
    route.add(Point(0, 0))
    route.add(Point(0, 2))
    result = route.length()
    call = "r = Route('Spacer'); r.add(Point(0, 0)); r.add(Point(0, 2)); r.length()"
    assert result == pytest.approx(2.0), f"{call} powinno zwrócić 2.0, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("coords", "expected"),
    [
        ([], 0),
        ([(0, 0)], 1),
        ([(0, 0), (1, 0), (0, 0)], 2),  # powrót do startu
        ([(0, 0), (0, 0), (0, 0)], 1),
        ([(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)], 4),
    ],
)
def test_unique_points(coords, expected):
    result = route_of(coords).unique_points()
    call = f"Route('Trasa', {points_text(coords)}).unique_points()"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
