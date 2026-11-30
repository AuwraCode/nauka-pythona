# Figury — uzupełnij klasy i funkcję oznaczone TODO.

import math
from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable


class Shape(ABC):
    """Figura: każda podklasa musi umieć policzyć pole i obwód."""

    # TODO: oznacz area i perimeter jako metody abstrakcyjne (@abstractmethod)
    def area(self):
        """Pole figury."""
        pass

    def perimeter(self):
        """Obwód figury."""
        pass

    def describe(self):
        """Circle(1).describe() -> "Circle: pole 3.14, obwód 6.28"."""
        # TODO
        pass


class Circle(Shape):
    """Koło o promieniu radius."""

    def __init__(self, radius):
        """Circle(1). TypeError dla nie-liczby; ValueError dla zera i wartości ujemnych."""
        # TODO
        pass

    def area(self):
        # TODO
        pass

    def perimeter(self):
        # TODO
        pass


class Rectangle(Shape):
    """Prostokąt o bokach width i height."""

    def __init__(self, width, height):
        """Rectangle(2, 3). TypeError dla nie-liczb; ValueError dla zera i wartości ujemnych."""
        # TODO
        pass

    def area(self):
        # TODO
        pass

    def perimeter(self):
        # TODO
        pass


class Square(Rectangle):
    """Kwadrat — prostokąt o równych bokach."""

    def __init__(self, side):
        """Square(2) — wywołaj super().__init__(side, side)."""
        # TODO
        pass


class HasArea(Protocol):
    """Protokół: każdy obiekt, który ma metodę area()."""

    # TODO: dodaj nad klasą @runtime_checkable, a w środku zadeklaruj metodę area(self) -> float


def total_area(items):
    """Suma pól obiektów spełniających HasArea: total_area([]) -> 0.

    TypeError dla elementu bez metody area().
    """
    # TODO
    pass
