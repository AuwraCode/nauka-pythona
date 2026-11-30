# Termostat — uzupełnij metody oznaczone TODO.


class Thermostat:
    """Termostat z zakresem 5–30 °C i historią ustawień."""

    def __init__(self, celsius):
        """Tworzy termostat z temperaturą początkową: Thermostat(20)."""
        # TODO: przygotuj pustą historię, a potem ustaw temperaturę przez setter (self.celsius = ...)
        pass

    @property
    def celsius(self):
        """Ustawiona temperatura w °C."""
        # TODO
        pass

    @celsius.setter
    def celsius(self, value):
        """Ustawia temperaturę w °C i dopisuje ją do historii.

        TypeError dla nie-liczb (także bool), ValueError poza zakresem 5–30.
        """
        # TODO
        pass

    @property
    def fahrenheit(self):
        """Temperatura w °F: Thermostat(20).fahrenheit -> 68.0."""
        # TODO
        pass

    @fahrenheit.setter
    def fahrenheit(self, value):
        """Ustawia temperaturę podaną w °F (przelicza na °C i zapisuje przez celsius).

        TypeError dla nie-liczb; ValueError, gdy po przeliczeniu wychodzi poza 5–30 °C.
        """
        # TODO
        pass

    @property
    def history(self):
        """Kopia listy udanych ustawień w °C: Thermostat(20).history -> [20]."""
        # TODO
        pass
