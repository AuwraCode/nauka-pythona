# Rozwiązanie wzorcowe — zasięg zmiennych i domknięcia.

from collections.abc import Callable


def is_int(value):
    """True dla int, ale nie dla bool."""
    return isinstance(value, int) and not isinstance(value, bool)


def make_counter(start: int = 0, step: int = 1) -> Callable[[], int]:
    """Zwraca licznik: każde wywołanie zwiększa wartość o step i ją zwraca."""
    # Sprawdzamy od razu — błąd ma polecieć przy tworzeniu licznika, nie przy pierwszym wywołaniu.
    if not is_int(start) or not is_int(step):
        raise TypeError("start i step muszą być typu int")
    if step == 0:
        raise ValueError("step nie może być zerem — licznik stałby w miejscu")
    value = start

    def counter():
        nonlocal value  # bez tego `value += step` zrobiłoby z value zmienną lokalną
        value += step
        return value

    return counter  # sama funkcja, bez nawiasów


def make_running_average() -> Callable[[float], float]:
    """Zwraca funkcję add(value), która dopisuje pomiar i zwraca średnią wszystkich dotąd."""
    total = 0
    count = 0

    def add(value):
        nonlocal total, count
        # Najpierw walidacja — po złym argumencie stan ma zostać nietknięty.
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"value musi być liczbą, a jest typu {type(value).__name__}")
        total += value
        count += 1
        return total / count

    return add


def make_multipliers(n: int) -> list[Callable[[float], float]]:
    """Zwraca listę n funkcji; funkcja o indeksie i mnoży argument przez i."""
    if not is_int(n):
        raise TypeError(f"n musi być typu int, a jest typu {type(n).__name__}")
    if n < 0:
        raise ValueError("n nie może być ujemne")

    def make_multiplier(factor):
        # Każde wywołanie make_multiplier ma własne factor — domknięcie zapamięta właśnie je.
        def multiply(x):
            return x * factor

        return multiply

    # Gdyby `def multiply` stało bezpośrednio w pętli, wszystkie funkcje widziałyby
    # tę samą zmienną pętli — i jej ostatnią wartość.
    return [make_multiplier(i) for i in range(n)]


def make_history(limit: int) -> tuple[Callable[[object], None], Callable[[], list]]:
    """Zwraca parę funkcji (add, get) ze wspólną historią ostatnich limit elementów."""
    if not is_int(limit):
        raise TypeError(f"limit musi być typu int, a jest typu {type(limit).__name__}")
    if limit < 1:
        raise ValueError("limit musi wynosić co najmniej 1")
    items = []  # wspólna dla add i get

    def add(item):
        items.append(item)  # zmieniamy listę, nie przypisujemy nazwy — nonlocal niepotrzebny
        if len(items) > limit:
            items.pop(0)  # najstarszy element wypada

    def get():
        return list(items)  # kopia — zmiany w wyniku nie ruszą historii

    return add, get
