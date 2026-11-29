# Instrukcje warunkowe — uzupełnij funkcje oznaczone TODO.

BASE_PRICE = 20.0  # cena bazowa biletu w zł


def grade(points):
    """Zwraca ocenę (2.0–5.0) za points punktów na 100: grade(79.5) -> 4.0.

    ValueError dla wartości spoza 0–100, TypeError dla nie-liczb (także bool).
    """
    # TODO
    pass


def years_label(years):
    """Zwraca liczbę lat z polską odmianą: years_label(22) -> "22 lata".

    ValueError dla liczby ujemnej, TypeError dla typu innego niż int (także bool).
    """
    # TODO
    pass


def ticket_price(age, is_student):
    """Zwraca cenę biletu z najkorzystniejszą zniżką: ticket_price(70, True) -> 10.0.

    ValueError dla ujemnego wieku.
    """
    # TODO
    pass
