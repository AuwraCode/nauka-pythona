# Rozwiązanie wzorcowe — przelicznik temperatur.

ABSOLUTE_ZERO = -273.15  # najniższa możliwa temperatura w stopniach Celsjusza
UNITS = ("C", "F", "K")


def check_number(value):
    """Zgłasza TypeError, jeśli value nie jest liczbą (bool się nie liczy)."""
    # bool sprawdzamy osobno, bo isinstance(True, int) zwraca True.
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"temperatura musi być liczbą, a jest typu {type(value).__name__}")


def check_unit(unit):
    """Zgłasza TypeError dla nie-napisu i ValueError dla nieznanej jednostki."""
    if not isinstance(unit, str):
        raise TypeError(f"jednostka musi być napisem, a jest typu {type(unit).__name__}")
    if unit not in UNITS:
        raise ValueError(f"nieznana jednostka: {unit!r} (dozwolone: C, F, K)")


def check_above_absolute_zero(celsius):
    """Zgłasza ValueError dla temperatury poniżej zera absolutnego."""
    if celsius < ABSOLUTE_ZERO:
        raise ValueError(f"{celsius} °C to mniej niż zero absolutne")


def to_celsius(value: float, unit: str) -> float:
    """Zamienia temperaturę z jednostki unit ("C", "F" albo "K") na stopnie Celsjusza.

    to_celsius(212, "F") -> 100.0
    """
    check_number(value)
    check_unit(unit)
    if unit == "F":
        celsius = (value - 32) * 5 / 9
    elif unit == "K":
        celsius = value - 273.15
    else:  # "C" — nic nie trzeba liczyć
        celsius = value
    check_above_absolute_zero(celsius)  # sprawdzamy wynik, bo granica jest w stopniach Celsjusza
    return celsius


def from_celsius(celsius: float, unit: str) -> float:
    """Zamienia temperaturę w stopniach Celsjusza na jednostkę unit ("C", "F" albo "K").

    from_celsius(100, "F") -> 212.0
    """
    check_number(celsius)
    check_unit(unit)
    check_above_absolute_zero(celsius)
    if unit == "F":
        return celsius * 9 / 5 + 32
    if unit == "K":
        return celsius + 273.15
    return celsius


def convert(value: float, from_unit: str, to_unit: str) -> float:
    """Zamienia temperaturę między dowolnymi jednostkami: convert(212, "F", "K") -> 373.15."""
    # Najpierw do Celsjusza, potem do jednostki docelowej — obie funkcje same zgłoszą błędy.
    return from_celsius(to_celsius(value, from_unit), to_unit)


def temperature_summary(readings: list[float]) -> tuple[float, float, float]:
    """Zwraca krotkę (najniższa, najwyższa, średnia) dla listy pomiarów."""
    # Typ sprawdzamy przed `not readings` — dla None samo `not readings` dałoby ValueError.
    if not isinstance(readings, list):
        raise TypeError(f"readings musi być listą, a jest typu {type(readings).__name__}")
    if not readings:
        raise ValueError("lista pomiarów nie może być pusta")
    average = sum(readings) / len(readings)
    return min(readings), max(readings), average  # trzy wartości = jedna krotka
