# Pierwsze testy — napisz testy funkcji is_leap_year i days_in_month.
# Ich kod leży w module target i go nie widzisz: testujesz według opisu w zadaniu.
from target import days_in_month, is_leap_year


def test_year_divisible_by_4_is_leap():
    assert is_leap_year(2024) is True


# TODO: dopisz kolejne testy (razem co najmniej 5) — każdy sprawdza jedną regułę z zadania.
# Pomyśl o latach, na których łatwo się pomylić, i o miesiącach z różnych części roku.
