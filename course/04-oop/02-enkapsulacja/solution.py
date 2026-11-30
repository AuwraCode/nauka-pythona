# Rozwiązanie wzorcowe — termostat.

MIN_CELSIUS = 5
MAX_CELSIUS = 30


def _check_number(value):
    """TypeError dla wszystkiego, co nie jest liczbą (bool to podtyp int, więc odrzucamy go osobno)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"temperatura musi być liczbą, a jest typu {type(value).__name__}")


class Thermostat:
    """Termostat z zakresem 5–30 °C i historią ustawień."""

    def __init__(self, celsius):
        self._history = []  # musi istnieć, zanim setter zechce do niej dopisać
        self.celsius = celsius  # setter: walidacja + wpis do historii

    @property
    def celsius(self):
        return self._celsius

    @celsius.setter
    def celsius(self, value):
        _check_number(value)
        if not MIN_CELSIUS <= value <= MAX_CELSIUS:
            raise ValueError(f"temperatura musi być w zakresie {MIN_CELSIUS}–{MAX_CELSIUS} °C")
        # Stan zmieniamy dopiero po wszystkich sprawdzeniach.
        self._celsius = value
        self._history.append(value)

    @property
    def fahrenheit(self):
        return self._celsius * 9 / 5 + 32

    @fahrenheit.setter
    def fahrenheit(self, value):
        _check_number(value)
        self.celsius = (value - 32) * 5 / 9  # zakres i historię obsłuży setter celsius

    @property
    def history(self):
        return list(self._history)  # kopia — z zewnątrz nie da się zmienić historii
