# Rozwiązanie wzorcowe — krotki i rozpakowywanie.


def distance(a, b):
    """Zwraca odległość między punktami a = (x1, y1) i b = (x2, y2)."""
    # Lista [3, 4] też dałaby się rozpakować — zadanie wymaga krotek, więc sprawdzamy typ.
    if not isinstance(a, tuple) or not isinstance(b, tuple):
        raise TypeError("punkty muszą być krotkami (x, y)")
    x1, y1 = a  # krotka o innej liczbie elementów -> ValueError zgłoszony przez rozpakowanie
    x2, y2 = b
    return ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5  # ** 0.5 to pierwiastek kwadratowy


def path_length(points):
    """Zwraca długość trasy przez kolejne punkty listy."""
    if not isinstance(points, list):
        raise TypeError(f"points musi być listą, a jest typu {type(points).__name__}")
    total = 0.0
    # zip(points, points[1:]) daje pary sąsiadów; dla 0 lub 1 punktu nie ma żadnej pary.
    for start, end in zip(points, points[1:]):
        total += distance(start, end)  # distance sprawdzi też poprawność każdego punktu
    return total


def bounding_box(points):
    """Zwraca ((min_x, min_y), (max_x, max_y)) — prostokąt obejmujący wszystkie punkty."""
    if not isinstance(points, list):
        raise TypeError(f"points musi być listą, a jest typu {type(points).__name__}")
    if not points:
        raise ValueError("pusta lista punktów nie ma prostokąta otaczającego")
    min_x, min_y = points[0]  # pierwszy punkt to na start i minimum, i maksimum
    max_x, max_y = points[0]
    for x, y in points[1:]:
        min_x = min(min_x, x)
        min_y = min(min_y, y)
        max_x = max(max_x, x)
        max_y = max(max_y, y)
    return (min_x, min_y), (max_x, max_y)  # krotka dwóch krotek
