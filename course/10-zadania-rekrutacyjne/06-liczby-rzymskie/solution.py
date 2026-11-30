# Rozwiązanie wzorcowe — liczby rzymskie.
# Obie funkcje działają w czasie O(1): liczby są ograniczone do 1–3999, więc zapis ma
# najwyżej 15 znaków, a tabela symboli — 13 pozycji.

# Wszystkie dozwolone „cegiełki” zapisu, od największej — razem z sześcioma parami odejmowania.
SYMBOLS = [
    (1000, "M"),
    (900, "CM"),
    (500, "D"),
    (400, "CD"),
    (100, "C"),
    (90, "XC"),
    (50, "L"),
    (40, "XL"),
    (10, "X"),
    (9, "IX"),
    (5, "V"),
    (4, "IV"),
    (1, "I"),
]
VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def to_roman(number):
    """Zamienia liczbę 1–3999 na zapis rzymski: to_roman(1994) -> "MCMXCIV"."""
    # bool sprawdzamy osobno, bo isinstance(True, int) zwraca True.
    if isinstance(number, bool) or not isinstance(number, int):
        raise TypeError(f"number musi być liczbą całkowitą, a jest typu {type(number).__name__}")
    if not 1 <= number <= 3999:
        raise ValueError(f"liczba {number} jest spoza zakresu 1–3999")
    parts = []
    for value, symbol in SYMBOLS:  # zachłannie: największa cegiełka, która jeszcze się mieści
        count, number = divmod(number, value)
        parts.append(symbol * count)
    return "".join(parts)


def from_roman(text):
    """Zamienia poprawny zapis rzymski na liczbę: from_roman("XLII") -> 42."""
    if not isinstance(text, str):
        raise TypeError(f"text musi być napisem, a jest typu {type(text).__name__}")
    if not text or any(char not in VALUES for char in text):
        raise ValueError(f"niepoprawny zapis rzymski: {text!r}")
    total = 0
    for index, char in enumerate(text):
        value = VALUES[char]
        # Mniejszy symbol przed większym odejmujemy (IV = 5 - 1), w pozostałych przypadkach dodajemy.
        if index + 1 < len(text) and value < VALUES[text[index + 1]]:
            total -= value
        else:
            total += value
    # Z „IIII” albo „IC” też da się policzyć jakąś liczbę, dlatego na końcu sprawdzamy zapis:
    # poprawny jest dokładnie ten napis, który dla tej liczby zwraca to_roman.
    if not 1 <= total <= 3999 or to_roman(total) != text:
        raise ValueError(f"niepoprawny zapis rzymski: {text!r}")
    return total
