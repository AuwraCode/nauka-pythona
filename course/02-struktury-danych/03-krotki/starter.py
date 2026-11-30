# Krotki i rozpakowywanie — uzupełnij funkcje oznaczone TODO.
# Punkty na płaszczyźnie to krotki (x, y).


def distance(a, b):
    """Zwraca odległość między punktami a i b: distance((0, 0), (3, 4)) -> 5.0.

    TypeError, jeśli któryś punkt nie jest krotką; ValueError, jeśli nie ma dokładnie 2 współrzędnych.
    """
    # TODO: rozpakuj oba punkty, a potem policz pierwiastek przez ** 0.5
    pass


def path_length(points):
    """Zwraca długość trasy przez kolejne punkty: path_length([(0, 0), (3, 4), (3, 0)]) -> 9.0.

    Mniej niż dwa punkty -> 0.0. TypeError, jeśli points nie jest listą.
    """
    # TODO: wykorzystaj distance
    pass


def bounding_box(points):
    """Zwraca ((min_x, min_y), (max_x, max_y)) dla listy punktów.

    bounding_box([(1, 5), (4, 2), (3, 8)]) -> ((1, 2), (4, 8))
    ValueError dla pustej listy, TypeError, jeśli points nie jest listą.
    """
    # TODO
    pass
