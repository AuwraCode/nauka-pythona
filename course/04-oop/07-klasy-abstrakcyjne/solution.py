# Rozwiązanie wzorcowe — figury.

import math
from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable


def _check_dimension(value, name):
    """Wymiar figury musi być dodatnią liczbą."""
    if not isinstance(value, (int, float)):
        raise TypeError(f"{name} musi być liczbą, a jest typu {type(value).__name__}")
    if value <= 0:
        raise ValueError(f"{name} musi być większy od zera")


class Shape(ABC):
    """Figura: każda podklasa musi umieć policzyć pole i obwód."""

    @abstractmethod
    def area(self):
        """Pole figury."""

    @abstractmethod
    def perimeter(self):
        """Obwód figury."""

    def describe(self):
        # Zwykła metoda napisana raz: korzysta z metod abstrakcyjnych przez self,
        # a type(self).__name__ to nazwa klasy obiektu (np. Square, a nie Shape).
        return f"{type(self).__name__}: pole {self.area():.2f}, obwód {self.perimeter():.2f}"


class Circle(Shape):
    """Koło o promieniu radius."""

    def __init__(self, radius):
        _check_dimension(radius, "radius")
        self.radius = radius

    def area(self):
        return math.pi * self.radius**2

    def perimeter(self):
        return 2 * math.pi * self.radius


class Rectangle(Shape):
    """Prostokąt o bokach width i height."""

    def __init__(self, width, height):
        _check_dimension(width, "width")
        _check_dimension(height, "height")
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height

    def perimeter(self):
        return 2 * (self.width + self.height)


class Square(Rectangle):
    """Kwadrat — prostokąt o równych bokach."""

    def __init__(self, side):
        super().__init__(side, side)  # walidacja, area() i perimeter() pochodzą z Rectangle


@runtime_checkable  # bez tego isinstance(obj, HasArea) zgłosiłoby TypeError
class HasArea(Protocol):
    """Protokół: każdy obiekt, który ma metodę area()."""

    def area(self) -> float: ...


def total_area(items):
    """Suma pól obiektów spełniających HasArea."""
    total = 0
    for item in items:  # dla None Python sam zgłosi TypeError
        if not isinstance(item, HasArea):
            raise TypeError(f"{type(item).__name__} nie ma metody area()")
        total += item.area()
    return total
