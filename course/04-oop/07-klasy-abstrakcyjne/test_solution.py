import math

import pytest

from solution import Circle, HasArea, Rectangle, Shape, Square, total_area


class Carpet:
    """Dywan z testów: nie dziedziczy po Shape, ale ma metodę area()."""

    def area(self):
        return 12.0


def test_shape_cannot_be_instantiated():
    with pytest.raises(TypeError):
        Shape()


def test_subclass_without_perimeter_is_still_abstract():
    class OnlyArea(Shape):
        def area(self):
            return 1.0

    with pytest.raises(TypeError):
        OnlyArea()


def test_subclass_without_area_is_still_abstract():
    class OnlyPerimeter(Shape):
        def perimeter(self):
            return 4.0

    with pytest.raises(TypeError):
        OnlyPerimeter()


def test_describe_works_for_any_complete_subclass():
    class Triangle(Shape):
        def area(self):
            return 6.0

        def perimeter(self):
            return 12.0

    result = Triangle().describe()
    expected = "Triangle: pole 6.00, obwód 12.00"
    assert result == expected, f"Triangle().describe() powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_figures_are_shapes():
    result = (
        isinstance(Circle(1), Shape),
        isinstance(Rectangle(1, 2), Shape),
        isinstance(Square(1), Rectangle),
        isinstance(Square(1), Shape),
    )
    expected = (True, True, True, True)
    call = (
        "(isinstance(Circle(1), Shape), isinstance(Rectangle(1, 2), Shape), "
        "isinstance(Square(1), Rectangle), isinstance(Square(1), Shape))"
    )
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("radius", "area", "perimeter"),
    [
        (1, math.pi, 2 * math.pi),
        (2.5, 19.634954084936208, 15.707963267948966),
        (0.5, 0.7853981633974483, math.pi),
    ],
)
def test_circle(radius, area, perimeter):
    circle = Circle(radius)
    result = circle.radius
    assert result == radius, f"Circle({radius!r}).radius powinno zwrócić {radius!r}, a zwróciło {result!r}"
    result = circle.area()
    assert result == pytest.approx(area), f"Circle({radius!r}).area() powinno zwrócić {area!r}, a zwróciło {result!r}"
    result = circle.perimeter()
    assert result == pytest.approx(perimeter), (
        f"Circle({radius!r}).perimeter() powinno zwrócić {perimeter!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("width", "height", "area", "perimeter"),
    [
        (2, 3, 6, 10),
        (1.5, 4, 6.0, 11.0),
        (5, 5, 25, 20),
    ],
)
def test_rectangle(width, height, area, perimeter):
    rectangle = Rectangle(width, height)
    call = f"Rectangle({width!r}, {height!r})"
    result = (rectangle.width, rectangle.height)
    assert result == (width, height), (
        f"r = {call}; (r.width, r.height) powinno zwrócić {(width, height)!r}, a zwróciło {result!r}"
    )
    result = rectangle.area()
    assert result == pytest.approx(area), f"{call}.area() powinno zwrócić {area!r}, a zwróciło {result!r}"
    result = rectangle.perimeter()
    assert result == pytest.approx(perimeter), f"{call}.perimeter() powinno zwrócić {perimeter!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("side", "area", "perimeter"),
    [
        (2, 4, 8),
        (0.5, 0.25, 2.0),
        (10, 100, 40),
    ],
)
def test_square(side, area, perimeter):
    square = Square(side)
    result = (square.width, square.height)
    assert result == (side, side), (
        f"s = Square({side!r}); (s.width, s.height) powinno zwrócić {(side, side)!r}, a zwróciło {result!r}"
    )
    result = square.area()
    assert result == pytest.approx(area), f"Square({side!r}).area() powinno zwrócić {area!r}, a zwróciło {result!r}"
    result = square.perimeter()
    assert result == pytest.approx(perimeter), (
        f"Square({side!r}).perimeter() powinno zwrócić {perimeter!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("cls", "args"),
    [
        (Circle, (0,)),
        (Circle, (-1,)),
        (Rectangle, (0, 2)),
        (Rectangle, (2, -1)),
        (Square, (0,)),
        (Square, (-3,)),
    ],
)
def test_dimensions_must_be_positive(cls, args):
    with pytest.raises(ValueError):
        cls(*args)


@pytest.mark.parametrize(
    ("cls", "args"),
    [
        (Circle, ("1",)),
        (Circle, (None,)),
        (Rectangle, (2, "3")),
        (Rectangle, (None, 2)),
        (Square, ([2],)),
    ],
)
def test_dimensions_must_be_numbers(cls, args):
    with pytest.raises(TypeError):
        cls(*args)


@pytest.mark.parametrize(
    ("cls", "args", "expected"),
    [
        (Circle, (1,), "Circle: pole 3.14, obwód 6.28"),
        (Circle, (2.5,), "Circle: pole 19.63, obwód 15.71"),
        (Rectangle, (2, 3), "Rectangle: pole 6.00, obwód 10.00"),
        (Square, (2,), "Square: pole 4.00, obwód 8.00"),  # nazwa klasy obiektu, nie Rectangle
    ],
)
def test_describe(cls, args, expected):
    result = cls(*args).describe()
    call = f"{cls.__name__}({', '.join(repr(arg) for arg in args)}).describe()"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_figures_satisfy_has_area():
    result = (isinstance(Circle(1), HasArea), isinstance(Square(2), HasArea))
    call = "(isinstance(Circle(1), HasArea), isinstance(Square(2), HasArea))"
    assert result == (True, True), f"{call} powinno zwrócić (True, True), a zwróciło {result!r}"


def test_any_object_with_area_satisfies_has_area():
    result = isinstance(Carpet(), HasArea)
    expected = True
    assert result == expected, f"isinstance(Carpet(), HasArea) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("item", ["kwadrat", 5, None, [1, 2]])
def test_objects_without_area_do_not_satisfy_has_area(item):
    result = isinstance(item, HasArea)
    expected = False
    assert result == expected, f"isinstance({item!r}, HasArea) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("items", "expected"),
    [
        ([], 0),
        ([(Square, (2,))], 4.0),
        ([(Circle, (1,)), (Square, (2,))], math.pi + 4),
        ([(Rectangle, (2, 3)), (Carpet, ())], 18.0),  # dywan nie jest figurą, ale ma area()
    ],
)
def test_total_area(items, expected):
    objects = [cls(*args) for cls, args in items]
    result = total_area(objects)
    call = "total_area([" + ", ".join(f"{cls.__name__}({', '.join(map(repr, args))})" for cls, args in items) + "])"
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("bad", ["kwadrat", None, 5])
def test_total_area_rejects_items_without_area(bad):
    with pytest.raises(TypeError):
        total_area([Square(1), bad])


def test_total_area_rejects_none():
    with pytest.raises(TypeError):
        total_area(None)
