# Przelicznik temperatur — uzupełnij funkcje oznaczone TODO.
# Każdej funkcji dopisz adnotacje typów dokładnie takie jak w treści zadania.


def to_celsius(value, unit):
    """Zamienia temperaturę z jednostki unit ("C", "F" albo "K") na stopnie Celsjusza.

    to_celsius(212, "F") -> 100.0
    TypeError dla nie-liczby albo jednostki, która nie jest napisem;
    ValueError dla nieznanej jednostki i wyniku poniżej -273.15.
    """
    # TODO: adnotacje typów (value: float, unit: str, wynik: float) i ciało funkcji
    pass


def from_celsius(celsius, unit):
    """Zamienia temperaturę w stopniach Celsjusza na jednostkę unit ("C", "F" albo "K").

    from_celsius(100, "F") -> 212.0
    Błędy jak w to_celsius; ValueError, gdy celsius < -273.15.
    """
    # TODO
    pass


def convert(value, from_unit, to_unit):
    """Zamienia temperaturę między dowolnymi jednostkami: convert(212, "F", "K") -> 373.15."""
    # TODO: wykorzystaj to_celsius i from_celsius
    pass


def temperature_summary(readings):
    """Zwraca krotkę (najniższa, najwyższa, średnia) dla listy pomiarów.

    temperature_summary([21.5, 18.0, 25.5]) -> (18.0, 25.5, 21.666666666666668)
    ValueError dla pustej listy, TypeError, gdy readings nie jest listą.
    """
    # TODO
    pass
