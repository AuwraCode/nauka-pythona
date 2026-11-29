# Rozwiązanie wzorcowe — kompresja RLE. Obie funkcje działają w czasie O(n).

DIGITS = "0123456789"


def rle_encode(text):
    """Koduje serie znaków: "aaabccdddd" -> "a3b1c2d4"."""
    if not isinstance(text, str):
        raise TypeError(f"text musi być napisem, a jest typu {type(text).__name__}")
    parts = []
    index = 0
    while index < len(text):
        char = text[index]
        if char in DIGITS:
            raise ValueError(f"tekst nie może zawierać cyfr (znaleziono {char!r})")
        run = 1
        while index + run < len(text) and text[index + run] == char:
            run += 1
        parts.append(f"{char}{run}")
        index += run  # przeskok za całą serię
    return "".join(parts)


def rle_decode(encoded):
    """Dekoduje: "a3b1c2d4" -> "aaabccdddd"."""
    if not isinstance(encoded, str):
        raise TypeError(f"encoded musi być napisem, a jest typu {type(encoded).__name__}")
    parts = []
    index = 0
    while index < len(encoded):
        char = encoded[index]
        if char in DIGITS:
            raise ValueError(f"pozycja {index}: oczekiwano znaku, a jest cyfra {char!r}")
        index += 1
        start = index
        while index < len(encoded) and encoded[index] in DIGITS:
            index += 1
        if start == index:
            raise ValueError(f"po znaku {char!r} brakuje liczby powtórzeń")
        count = int(encoded[start:index])
        if count == 0:
            raise ValueError("seria nie może mieć długości 0")
        parts.append(char * count)
    return "".join(parts)
