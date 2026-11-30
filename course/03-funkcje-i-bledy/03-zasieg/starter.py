# Zasięg zmiennych i domknięcia — uzupełnij funkcje oznaczone TODO.
# Każda z nich zwraca funkcję (albo funkcje) zdefiniowaną w środku.

from collections.abc import Callable


def make_counter(start: int = 0, step: int = 1) -> Callable[[], int]:
    """Zwraca licznik: każde wywołanie zwiększa wartość o step i zwraca nową wartość.

    c = make_counter(10, 5); c() -> 15; c() -> 20
    TypeError, gdy start albo step nie jest int; ValueError, gdy step == 0.
    """
    # TODO: sprawdź argumenty, zdefiniuj wewnętrzną funkcję counter() i zwróć ją (bez nawiasów)
    pass


def make_running_average() -> Callable[[float], float]:
    """Zwraca funkcję add(value), która dopisuje pomiar i zwraca średnią wszystkich dotąd.

    add = make_running_average(); add(10) -> 10.0; add(20) -> 15.0
    add z nie-liczbą zgłasza TypeError i nie zmienia stanu.
    """
    # TODO
    pass


def make_multipliers(n: int) -> list[Callable[[float], float]]:
    """Zwraca listę n funkcji; funkcja o indeksie i mnoży argument przez i.

    [f(10) for f in make_multipliers(4)] -> [0, 10, 20, 30]
    ValueError dla ujemnego n, TypeError dla n innego niż int.
    """
    # TODO: uważaj na zmienną pętli w domknięciu (patrz lekcja)
    pass


def make_history(limit: int) -> tuple[Callable[[object], None], Callable[[], list]]:
    """Zwraca parę funkcji (add, get) ze wspólną historią ostatnich limit elementów.

    add, get = make_history(2); add("a"); add("b"); add("c"); get() -> ["b", "c"]
    get() zwraca kopię listy. ValueError dla limit < 1, TypeError dla limit innego niż int.
    """
    # TODO
    pass
