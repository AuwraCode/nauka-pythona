import pytest

from solution import max_profit


@pytest.mark.parametrize(
    ("prices", "expected"),
    [
        ([12, 9, 14, 8, 11, 10], 5),
        ([5, 30, 1, 20], 25),  # najniższa cena wypada po najwyższej
        ([3, 8, 2, 9], 7),  # lepsze minimum pojawia się później
        ([9, 2, 8, 1, 7], 6),
        ([10, 1, 10, 1, 10], 9),  # powtórzone ceny
        ([1, 2, 3, 4, 5], 4),  # ceny tylko rosną: kupno pierwszego, sprzedaż ostatniego dnia
        ([4, 0, 0, 5], 5),  # cena 0 też jest ceną
        ([1, 2], 1),
        ([20, 18, 15, 15, 9], 0),  # ceny tylko spadają
        ([2, 1], 0),
        ([3, 3, 3], 0),  # ceny stoją w miejscu
        ([42], 0),  # jedna cena
        ([], 0),  # brak cen
    ],
)
def test_max_profit(prices, expected):
    call = f"max_profit({prices!r})"
    result = max_profit(prices)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
