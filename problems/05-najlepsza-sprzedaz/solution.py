# Najlepszy moment na sprzedaż — rozwiązanie wzorcowe.
# Złożoność: O(n) czasu i O(1) pamięci.


def max_profit(prices):
    """Zwraca największy zysk z jednego kupna i późniejszej sprzedaży albo 0."""
    if len(prices) < 2:
        return 0  # bez dwóch różnych dni nie ma transakcji
    best = 0  # „nic nie kupuję” daje zysk 0, więc wynik nigdy nie jest ujemny
    cheapest = prices[0]  # najniższa cena spośród dni przed dniem bieżącym
    for price in prices:
        # Sprzedaż dziś opłaca się najbardziej po kupnie w najtańszym z minionych dni.
        # Najpierw zysk, potem aktualizacja minimum — kupno musi być przed sprzedażą.
        # (W pierwszym obrocie price - cheapest to 0, więc nic się nie psuje).
        best = max(best, price - cheapest)
        cheapest = min(cheapest, price)
    return best
