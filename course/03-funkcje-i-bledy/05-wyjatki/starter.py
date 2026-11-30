# Wyjątki — uzupełnij funkcje oznaczone TODO.

from collections.abc import Callable


def safe_divide(a: float, b: float) -> float | None:
    """Zwraca a / b albo None, gdy b jest zerem.

    safe_divide(10, 4) -> 2.5; safe_divide(5, 0) -> None
    Inne błędy (np. TypeError dla safe_divide("10", 2)) mają polecieć dalej.
    """
    # TODO: try / except ZeroDivisionError
    pass


def sum_valid(values: list[str]) -> tuple[int, list[str]]:
    """Sumuje napisy będące liczbami całkowitymi; zwraca (suma, lista odrzuconych napisów).

    sum_valid(["10", " 5 ", "abc", "-3"]) -> (12, ["abc"])
    Łapie tylko ValueError — TypeError (np. dla None) leci dalej.
    """
    # TODO: try / except / else w pętli
    pass


def safe_get(data, *path, default=None):
    """Zwraca wartość spod ścieżki kluczy/indeksów albo default, gdy po drodze czegoś brakuje.

    safe_get({"user": {"langs": ["python", "sql"]}}, "user", "langs", 1) -> "sql"
    safe_get({"user": {}}, "user", "age", default=0) -> 0
    """
    # TODO
    pass


def run_logged(func: Callable[[], object], log: list[str]) -> object:
    """Wywołuje func() i zapisuje w log przebieg: "start", "sukces" albo "błąd: ...", "koniec".

    Zwraca wynik func(), a po ValueError — None. Inne wyjątki lecą dalej, ale "koniec"
    i tak trafia do logu. TypeError (przed "start"), gdy func nie jest funkcją.
    """
    # TODO: try / except / else / finally
    pass
