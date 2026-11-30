# Dekoratory — uzupełnij funkcje oznaczone TODO.

import functools
import time
from collections.abc import Callable


def count_calls(func: Callable) -> Callable:
    """Dekorator: liczy wywołania funkcji w atrybucie calls (zaczyna od 0).

    Liczy też wywołania, które kończą się wyjątkiem. Zachowuje __name__ i __doc__.
    TypeError, gdy func nie jest funkcją.
    """
    # TODO: wrapper z *args, **kwargs, @functools.wraps(func) i atrybut wrapper.calls
    pass


def timed(func: Callable) -> Callable:
    """Dekorator: zapisuje czas ostatniego wywołania w sekundach w atrybucie last_duration.

    Przed pierwszym wywołaniem last_duration to None; czas zapisuje się także wtedy,
    gdy funkcja zgłosi wyjątek. Zachowuje __name__ i __doc__. TypeError dla nie-funkcji.
    """
    # TODO: time.perf_counter() i try / finally
    pass


def retry(times: int = 3, exceptions: type[Exception] | tuple[type[Exception], ...] = (Exception,)) -> Callable:
    """Fabryka dekoratorów: @retry(times=3, exceptions=(ConnectionError,)).

    Ponawia wywołanie do times razy, gdy funkcja zgłosi wyjątek z exceptions; po ostatniej
    nieudanej próbie zgłasza ostatni wyjątek. Inne wyjątki lecą od razu.
    TypeError, gdy times nie jest int; ValueError, gdy times < 1.
    """
    # TODO: sprawdź argumenty, a potem zdefiniuj decorator(func) z wrapperem w środku
    pass
