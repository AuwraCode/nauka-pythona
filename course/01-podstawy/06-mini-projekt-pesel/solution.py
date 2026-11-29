# Rozwiązanie wzorcowe — walidator PESEL.

WEIGHTS = [1, 3, 7, 9, 1, 3, 7, 9, 1, 3]  # wagi do cyfry kontrolnej
DIGITS = "0123456789"
# Pary (dodatek do miesiąca, pierwszy rok stulecia).
CENTURIES = [(80, 1800), (0, 1900), (20, 2000), (40, 2100), (60, 2200)]


def _control_digit(pesel):
    """Cyfra kontrolna policzona z pierwszych 10 cyfr."""
    total = 0
    for i in range(10):
        total += int(pesel[i]) * WEIGHTS[i]
    return (10 - total % 10) % 10


def _decode_date(pesel):
    """Zwraca (rok, miesiąc, dzień) albo None, jeśli miesiąc lub dzień są niepoprawne."""
    coded_month = int(pesel[2:4])
    day = int(pesel[4:6])
    if not 1 <= day <= 31:
        return None
    for offset, century in CENTURIES:
        month = coded_month - offset
        if 1 <= month <= 12:  # przedziały się nie nakładają, więc pasuje co najwyżej jeden
            return century + int(pesel[0:2]), month, day
    return None


def is_valid_pesel(pesel):
    """Zwraca True, jeśli pesel to poprawny numer PESEL (format, cyfra kontrolna, data)."""
    if not isinstance(pesel, str):
        raise TypeError(f"PESEL musi być napisem, a jest typu {type(pesel).__name__}")
    if len(pesel) != 11:
        return False
    for char in pesel:
        if char not in DIGITS:  # tylko cyfry 0–9 (isdigit() przepuściłby np. „²”)
            return False
    if _control_digit(pesel) != int(pesel[10]):
        return False
    return _decode_date(pesel) is not None


def pesel_gender(pesel):
    """Zwraca "F" albo "M"."""
    if not is_valid_pesel(pesel):  # TypeError dla nie-napisów zgłosi już is_valid_pesel
        raise ValueError(f"niepoprawny PESEL: {pesel!r}")
    return "F" if int(pesel[9]) % 2 == 0 else "M"


def pesel_birth_date(pesel):
    """Zwraca datę urodzenia w formacie "RRRR-MM-DD"."""
    if not is_valid_pesel(pesel):
        raise ValueError(f"niepoprawny PESEL: {pesel!r}")
    year, month, day = _decode_date(pesel)  # rozpakowanie trzech wartości naraz
    return f"{year}-{month:02}-{day:02}"
