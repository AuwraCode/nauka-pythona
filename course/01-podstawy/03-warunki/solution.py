# Rozwiązanie wzorcowe — instrukcje warunkowe.

BASE_PRICE = 20.0  # cena bazowa biletu w zł


def grade(points):
    """Zwraca ocenę (2.0–5.0) za points punktów na 100."""
    # bool sprawdzamy pierwszy, bo isinstance(True, int) zwraca True.
    if isinstance(points, bool) or not isinstance(points, (int, float)):
        raise TypeError(f"points musi być liczbą, a jest typu {type(points).__name__}")
    if not 0 <= points <= 100:
        raise ValueError("points musi być w zakresie 0–100")
    # Progi od najwyższego: do każdego kolejnego if dochodzą tylko mniejsze wartości.
    if points >= 90:
        return 5.0
    if points >= 80:
        return 4.5
    if points >= 70:
        return 4.0
    if points >= 60:
        return 3.5
    if points >= 50:
        return 3.0
    return 2.0


def years_label(years):
    """Zwraca liczbę lat z polską odmianą."""
    if isinstance(years, bool) or not isinstance(years, int):
        raise TypeError(f"years musi być typu int, a jest typu {type(years).__name__}")
    if years < 0:
        raise ValueError("years nie może być ujemne")
    if years == 1:
        word = "rok"
    elif 2 <= years % 10 <= 4 and not 12 <= years % 100 <= 14:
        word = "lata"
    else:
        word = "lat"
    return f"{years} {word}"


def ticket_price(age, is_student):
    """Zwraca cenę biletu z najkorzystniejszą zniżką."""
    if age < 0:  # dla None albo napisu samo porównanie zgłosi TypeError
        raise ValueError("wiek nie może być ujemny")
    # Od największej zniżki do najmniejszej — pierwsza pasująca jest najkorzystniejsza.
    if age < 7:
        return 0.0
    if is_student or age < 18:
        return BASE_PRICE * 0.5
    if age >= 65:
        return BASE_PRICE * 0.7
    return BASE_PRICE
