# Rozwiązanie wzorcowe — napisy i ich metody.


def initials(full_name):
    """Zwraca inicjały: "jan maria kowalski" -> "J.M.K."."""
    # Bez sprawdzenia None albo lista dałyby AttributeError zamiast TypeError.
    if not isinstance(full_name, str):
        raise TypeError(f"full_name musi być napisem, a jest typu {type(full_name).__name__}")
    result = ""
    for word in full_name.split():  # split() bez argumentu pomija nadmiarowe spacje
        result += word[0].upper() + "."
    return result


def is_palindrome(text):
    """Zwraca True dla palindromu, ignorując wielkość liter i znaki inne niż litery i cyfry."""
    if not isinstance(text, str):
        raise TypeError(f"text musi być napisem, a jest typu {type(text).__name__}")
    cleaned = ""
    for char in text.lower():
        if char.isalnum():
            cleaned += char
    return cleaned == cleaned[::-1]


def mask_card_number(number):
    """Maskuje wszystkie cyfry poza czterema ostatnimi; inne znaki zostają bez zmian."""
    if not isinstance(number, str):
        raise TypeError(f"number musi być napisem, a jest typu {type(number).__name__}")
    digit_count = 0
    for char in number:
        if char.isdigit():
            digit_count += 1
    to_mask = digit_count - 4  # ujemne lub zero = nic do maskowania

    parts = []
    for char in number:
        if char.isdigit() and to_mask > 0:
            parts.append("*")
            to_mask -= 1
        else:
            parts.append(char)
    return "".join(parts)
