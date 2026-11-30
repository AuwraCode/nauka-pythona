# Rozwiązanie wzorcowe — kolory.

import string


class Color:
    """Kolor RGB: trzy składowe od 0 do 255."""

    def __init__(self, r, g, b):
        for name, value in (("r", r), ("g", g), ("b", b)):
            # bool to podtyp int, więc odrzucamy go osobno.
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"{name} musi być typu int, a jest typu {type(value).__name__}")
            if not 0 <= value <= 255:
                raise ValueError(f"{name} musi być w zakresie 0–255, a jest {value}")
        self.r = r
        self.g = g
        self.b = b

    def to_hex(self):
        # :02x — dwie cyfry szesnastkowe, małe litery, zero na początku dla wartości < 16.
        return f"#{self.r:02x}{self.g:02x}{self.b:02x}"

    @staticmethod
    def is_valid_hex(text):
        # Bez self i cls: to zwykła funkcja pomocnicza, którą trzymamy w klasie.
        if not isinstance(text, str):
            return False
        if len(text) != 7 or not text.startswith("#"):
            return False
        for char in text[1:]:
            if char not in string.hexdigits:  # znak po znaku — int(..., 16) przepuściłby "0x", "-" i "_"
                return False
        return True

    @classmethod
    def from_hex(cls, text):
        if not isinstance(text, str):
            raise TypeError(f"text musi być napisem, a jest typu {type(text).__name__}")
        if not cls.is_valid_hex(text):
            raise ValueError(f"kolor ma mieć postać #rrggbb, a jest {text!r}")
        red, green, blue = int(text[1:3], 16), int(text[3:5], 16), int(text[5:7], 16)
        return cls(red, green, blue)  # cls, a nie Color — podklasa dostanie obiekt swojej klasy

    @classmethod
    def gray(cls, level):
        return cls(level, level, level)  # walidację robi __init__
