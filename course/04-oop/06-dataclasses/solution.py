# Rozwiązanie wzorcowe — trasa z punktów.

import math
from dataclasses import dataclass, field, replace


def _is_number(value):
    """int albo float, ale nie bool (bool to podtyp int)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


@dataclass(frozen=True)  # niezmienny, a przez to haszowalny
class Point:
    """Punkt na płaszczyźnie."""

    x: float
    y: float

    def __post_init__(self):
        # Adnotacje typów niczego nie sprawdzają — walidacja należy do nas.
        if not _is_number(self.x) or not _is_number(self.y):
            raise TypeError(f"współrzędne muszą być liczbami, a są: x={self.x!r}, y={self.y!r}")

    def distance_to(self, other):
        if not isinstance(other, Point):
            raise TypeError(f"odległość liczymy do Point, a nie do {type(other).__name__}")
        return math.hypot(other.x - self.x, other.y - self.y)

    def moved(self, dx, dy):
        # Nie zmieniamy self (frozen) — replace tworzy nowy punkt z podmienionymi polami.
        return replace(self, x=self.x + dx, y=self.y + dy)


@dataclass
class Route:
    """Trasa: nazwa i lista punktów."""

    name: str
    points: list[Point] = field(default_factory=list)  # nowa lista dla każdej trasy

    def __post_init__(self):
        for point in self.points:
            if not isinstance(point, Point):
                raise TypeError(f"trasa składa się z Point, a nie z {type(point).__name__}")

    def add(self, point):
        if not isinstance(point, Point):
            raise TypeError(f"do trasy można dodać tylko Point, a nie {type(point).__name__}")
        self.points.append(point)

    def length(self):
        total = 0.0
        for i in range(1, len(self.points)):  # od 1 — każdy odcinek łączy punkt z poprzednim
            total += self.points[i - 1].distance_to(self.points[i])
        return total

    def unique_points(self):
        return len(set(self.points))  # równe punkty mają równe hashe, więc liczą się raz
