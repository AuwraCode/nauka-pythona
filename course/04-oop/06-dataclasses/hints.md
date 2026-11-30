## Podpowiedź 1

W `Point` wystarczy zmienić dekorator na `@dataclass(frozen=True)` — `__init__`, `__repr__`, `__eq__`
i `__hash__` wygeneruje Python. Walidację typów napisz w `__post_init__(self)`: Python wywoła ją sam
na końcu `__init__`. Pamiętaj o osobnym sprawdzeniu `isinstance(value, bool)`.

## Podpowiedź 2

W `distance_to` sprawdź najpierw `isinstance(other, Point)`, a potem policz
`math.hypot(other.x - self.x, other.y - self.y)`. Punkt jest niezmienny, więc `moved` nie zmienia
`self.x` — tworzy i zwraca nowy obiekt: `Point(self.x + dx, ...)` albo `dataclasses.replace(self, x=..., y=...)`.

## Podpowiedź 3

Pole `points` zapisz jako `points: list[Point] = field(default_factory=list)` — `list` bez nawiasów, bo
`field` sam wywoła go dla każdej nowej trasy. W `length()` przejdź pętlą po indeksach od 1 i dodawaj
`self.points[i - 1].distance_to(self.points[i])`. `unique_points()` to długość zbioru zbudowanego
z punktów — zadziała, bo zamrożone punkty są haszowalne.
