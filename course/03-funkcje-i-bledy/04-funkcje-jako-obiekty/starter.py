# Funkcje jako obiekty — uzupełnij funkcje oznaczone TODO.

from collections.abc import Callable

# TODO: słownik operacji: "+", "-", "*", "/", "max", "min" -> funkcja dwóch argumentów
OPERATIONS = {}


def apply_operation(a: float, op: str, b: float) -> float:
    """Wykonuje operację op na liczbach a i b: apply_operation(2, "+", 3) -> 5.

    TypeError dla nie-liczb i op innego niż napis, ValueError ("nieznana operacja: ...")
    dla nieznanej operacji. Dzielenie przez zero kończy się ZeroDivisionError.
    """
    # TODO: wyjmij funkcję ze słownika OPERATIONS i ją wywołaj
    pass


def sort_words(words: list[str]) -> list[str]:
    """Zwraca nową listę: najdłuższe słowa najpierw, przy równej długości alfabetycznie
    bez względu na wielkość liter.

    sort_words(["kot", "Ala", "pies", "be"]) -> ["pies", "Ala", "kot", "be"]
    TypeError, gdy któryś element nie jest napisem.
    """
    # TODO: sorted(..., key=lambda ...)
    pass


def filter_map(items: list, predicate: Callable, transform: Callable) -> list:
    """Zwraca transform(x) dla każdego x z items, dla którego predicate(x) jest prawdziwe.

    filter_map([1, -2, 3], lambda x: x > 0, lambda x: x * 10) -> [10, 30]
    TypeError, gdy predicate albo transform nie jest funkcją.
    """
    # TODO: map i filter
    pass


def pipeline(*funcs: Callable) -> Callable:
    """Zwraca funkcję, która przepuszcza wartość przez wszystkie funkcje od lewej do prawej.

    pipeline(str.strip, str.lower)("  ABC ") -> "abc"; pipeline()(42) -> 42
    TypeError (od razu, w pipeline), gdy któryś argument nie jest funkcją.
    """
    # TODO
    pass
