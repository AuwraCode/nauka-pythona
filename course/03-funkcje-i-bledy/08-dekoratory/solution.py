# Rozwiązanie wzorcowe — dekoratory.

import functools
import time
from collections.abc import Callable


def count_calls(func: Callable) -> Callable:
    """Dekorator: liczy wywołania funkcji w atrybucie calls."""
    if not callable(func):
        raise TypeError(f"count_calls można nałożyć tylko na funkcję, a nie na {type(func).__name__}")

    @functools.wraps(func)  # kopiuje __name__, __doc__ i inne metadane z func na wrapper
    def wrapper(*args, **kwargs):
        wrapper.calls += 1  # przed wywołaniem — liczy się też wywołanie, które skończy się wyjątkiem
        return func(*args, **kwargs)

    wrapper.calls = 0  # atrybut funkcji: każdy udekorowany wrapper ma własny licznik
    return wrapper


def timed(func: Callable) -> Callable:
    """Dekorator: zapisuje czas ostatniego wywołania (w sekundach) w atrybucie last_duration."""
    if not callable(func):
        raise TypeError(f"timed można nałożyć tylko na funkcję, a nie na {type(func).__name__}")

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            # finally: czas zapisze się także wtedy, gdy func zgłosi wyjątek.
            wrapper.last_duration = time.perf_counter() - start

    wrapper.last_duration = None  # jeszcze nic nie zmierzono
    return wrapper


def retry(times: int = 3, exceptions: type[Exception] | tuple[type[Exception], ...] = (Exception,)) -> Callable:
    """Fabryka dekoratorów: ponawia wywołanie do times razy, gdy poleci wyjątek z exceptions."""
    # Argumenty sprawdzamy od razu — przy @retry(...), zanim cokolwiek zostanie udekorowane.
    # (Przy @retry bez nawiasów times byłoby funkcją, więc też skończy się czytelnym TypeError.)
    if isinstance(times, bool) or not isinstance(times, int):
        raise TypeError(f"times musi być typu int, a jest typu {type(times).__name__}")
    if times < 1:
        raise ValueError("times musi wynosić co najmniej 1")

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)  # sukces kończy pętlę i całą funkcję
                except exceptions:  # działa i dla jednej klasy, i dla krotki klas
                    if attempt == times:
                        raise  # ostatnia próba — ten sam wyjątek leci dalej
            # Tu nie dojdziemy: każdy obrót kończy się return albo raise.

        return wrapper

    return decorator
