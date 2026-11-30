# Rozwiązanie wzorcowe — testy is_leap_year i days_in_month.
# Każdy test sprawdza jedną regułę z opisu zadania, a nazwa mówi, którą.
from target import days_in_month, is_leap_year

# --- is_leap_year: po jednym teście na każdą regułę kalendarza ---


def test_year_divisible_by_4_is_leap():
    assert is_leap_year(2024) is True


def test_year_not_divisible_by_4_is_not_leap():
    assert is_leap_year(2023) is False


def test_century_year_is_not_leap():
    # wyjątek od reguły „co 4 lata”: pełne stulecia nie są przestępne...
    assert is_leap_year(1900) is False


def test_year_divisible_by_400_is_leap():
    # ...chyba że dzielą się przez 400 — wyjątek od wyjątku
    assert is_leap_year(2000) is True


# --- days_in_month: każdy rodzaj miesiąca i luty w każdym rodzaju roku ---


def test_february_has_29_days_in_leap_year():
    assert days_in_month(2024, 2) == 29


def test_february_has_28_days_in_common_year():
    assert days_in_month(2023, 2) == 28


def test_february_in_century_year_has_28_days():
    # days_in_month mogłaby liczyć przestępność po swojemu — sprawdzamy trudny rok
    assert days_in_month(1900, 2) == 28


def test_april_has_30_days():
    assert days_in_month(2026, 4) == 30


def test_january_has_31_days():
    assert days_in_month(2026, 1) == 31


def test_august_has_31_days():
    # lipiec i sierpień mają po 31 dni — tu psuje się reguła „co drugi miesiąc”
    assert days_in_month(2026, 8) == 31


def test_december_has_31_days():
    # ostatni miesiąc to granica zakresu — warto ją sprawdzić osobno
    assert days_in_month(2026, 12) == 31
