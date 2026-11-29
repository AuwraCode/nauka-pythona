# Rozwiązanie wzorcowe — operatory i liczby.


def is_leap_year(year):
    """Zwraca True, jeśli rok jest przestępny."""
    # Bez tego sprawdzenia 2024.0 % 4 dałoby 0.0 i float przeszedłby bez błędu.
    if not isinstance(year, int):
        raise TypeError(f"year musi być typu int, a jest typu {type(year).__name__}")
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def format_duration(seconds):
    """Zwraca czas w formacie H:MM:SS."""
    if not isinstance(seconds, int):
        raise TypeError(f"seconds musi być typu int, a jest typu {type(seconds).__name__}")
    if seconds < 0:
        raise ValueError("seconds nie może być ujemne")
    hours = seconds // 3600
    minutes = seconds % 3600 // 60
    secs = seconds % 60
    return f"{hours}:{minutes:02}:{secs:02}"


def split_bill(total, people):
    """Zwraca kwotę na osobę zaokrągloną do 2 miejsc po przecinku."""
    # Porównania same zgłoszą TypeError dla None albo napisu.
    if people < 1:
        raise ValueError("people musi być co najmniej 1")
    if total < 0:
        raise ValueError("total nie może być ujemne")
    return round(total / people, 2)


def clamp(value, low, high):
    """Przycina value do przedziału [low, high]."""
    if low > high:
        raise ValueError("low nie może być większe niż high")
    return min(max(value, low), high)
