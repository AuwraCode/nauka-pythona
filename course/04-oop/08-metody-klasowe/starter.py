# Kolory — uzupełnij metody oznaczone TODO.

import string


class Color:
    """Kolor RGB: trzy składowe od 0 do 255."""

    def __init__(self, r, g, b):
        """Color(255, 136, 0).

        TypeError dla składowej, która nie jest int (także dla bool); ValueError poza zakresem 0–255.
        """
        # TODO
        pass

    def to_hex(self):
        """Color(255, 136, 0).to_hex() -> "#ff8800"."""
        # TODO
        pass

    @staticmethod
    def is_valid_hex(text):
        """Czy text to napis postaci #rrggbb? Color.is_valid_hex("#FF8800") -> True.

        Dla wartości, które nie są napisem, zwraca False (bez wyjątku).
        """
        # TODO: przyda się string.hexdigits
        pass

    @classmethod
    def from_hex(cls, text):
        """Color.from_hex("#ff8800") -> kolor (255, 136, 0).

        TypeError, gdy text nie jest napisem; ValueError dla złego formatu.
        """
        # TODO
        pass

    @classmethod
    def gray(cls, level):
        """Color.gray(128) -> kolor (128, 128, 128)."""
        # TODO
        pass
