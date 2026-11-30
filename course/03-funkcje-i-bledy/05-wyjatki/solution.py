# Rozwiązanie wzorcowe — wyjątki: try / except / else / finally.

from collections.abc import Callable


def safe_divide(a: float, b: float) -> float | None:
    """Zwraca a / b albo None, gdy b jest zerem."""
    try:
        return a / b
    except ZeroDivisionError:  # tylko ten wyjątek — TypeError ma polecieć dalej
        return None


def sum_valid(values: list[str]) -> tuple[int, list[str]]:
    """Sumuje napisy będące liczbami całkowitymi; zwraca (suma, lista odrzuconych napisów)."""
    total = 0
    invalid = []
    for text in values:  # dla None pętla sama zgłosi TypeError
        try:
            number = int(text)  # int sam pomija spacje na brzegach
        except ValueError:
            invalid.append(text)  # jeden zły element nie przerywa całej pętli
        else:
            total += number  # tylko gdy int() się udało
    return total, invalid


def safe_get(data, *path, default=None):
    """Zwraca wartość spod ścieżki kluczy/indeksów albo default, gdy po drodze czegoś brakuje."""
    try:
        for key in path:
            data = data[key]
    except (KeyError, IndexError, TypeError):
        # KeyError — brak klucza, IndexError — indeks poza listą,
        # TypeError — wartości nie da się indeksować (np. None, liczba) albo zły typ indeksu.
        return default
    return data


def run_logged(func: Callable[[], object], log: list[str]) -> object:
    """Wywołuje func() i zapisuje w log przebieg: start, sukces albo błąd, koniec."""
    if not callable(func):
        raise TypeError("func musi być funkcją")  # przed "start" — log zostaje pusty
    log.append("start")
    try:
        result = func()
    except ValueError as error:
        log.append(f"błąd: {error}")
        return None  # finally i tak wykona się przed wyjściem z funkcji
    else:
        log.append("sukces")
        return result
    finally:
        log.append("koniec")  # zawsze: po sukcesie, po ValueError i przy każdym innym wyjątku
