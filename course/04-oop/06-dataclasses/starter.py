# Trasa z punktów — uzupełnij klasy oznaczone TODO.

import math
from dataclasses import dataclass, field


@dataclass  # TODO: punkt ma być niezmienny (frozen)
class Point:
    """Punkt na płaszczyźnie: Point(1, 2) -> Point(x=1, y=2)."""

    x: float
    y: float

    def __post_init__(self):
        """TypeError, gdy x albo y nie jest liczbą (int albo float, ale nie bool)."""
        # TODO
        pass

    def distance_to(self, other):
        """Odległość do innego punktu: Point(0, 0).distance_to(Point(3, 4)) -> 5.0.

        TypeError, gdy other nie jest Point.
        """
        # TODO
        pass

    def moved(self, dx, dy):
        """Nowy punkt przesunięty o dx, dy: Point(1, 2).moved(3, -1) -> Point(x=4, y=1)."""
        # TODO
        pass


@dataclass
class Route:
    """Trasa: nazwa i lista punktów."""

    name: str
    points: list[Point] = None  # TODO: domyślnie nowa, pusta lista dla każdej trasy — użyj field()

    def __post_init__(self):
        """TypeError, gdy któryś element początkowej listy points nie jest Point."""
        # TODO
        pass

    def add(self, point):
        """Dopisuje punkt na koniec trasy. TypeError, gdy point nie jest Point."""
        # TODO
        pass

    def length(self):
        """Suma odległości między kolejnymi punktami; mniej niż dwa punkty -> 0."""
        # TODO
        pass

    def unique_points(self):
        """Liczba różnych punktów na trasie."""
        # TODO
        pass
