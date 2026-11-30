# Zadanie „Niecierpliwy klient” — uzupełnij korutyny oznaczone TODO.
# Limity (timeout, deadline): TypeError dla nie-liczby, ValueError dla wartości <= 0.
import asyncio


async def fetch_or_default(url, fetch, timeout, default=None):
    """Zwraca await fetch(url), jeśli zdąży w ciągu timeout sekund, a w przeciwnym razie default.

    Inne wyjątki z fetch (np. ConnectionError) lecą dalej.
    """
    # TODO: asyncio.wait_for(...) i except TimeoutError
    pass


async def fetch_with_retries(url, fetch, timeout, attempts):
    """Najwyżej attempts prób, każda z własnym limitem timeout. Zwraca pierwszą udaną odpowiedź.

    TimeoutError, gdy żadna próba nie zdąży. TypeError / ValueError dla złego attempts.
    """
    # TODO
    pass


async def fetch_until_deadline(urls, fetch, deadline):
    """Pobiera adresy po kolei z jednym wspólnym limitem deadline.

    Zwraca krotkę (results, skipped): {url: odpowiedź} i listę pominiętych adresów.
    """
    # TODO: async with asyncio.timeout(deadline): ... — a try / except TimeoutError na zewnątrz
    pass
