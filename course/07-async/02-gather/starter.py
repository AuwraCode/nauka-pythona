# Zadanie „Sprawdzanie stron” — uzupełnij korutyny oznaczone TODO.
# fetch(url) to korutyna z testów: await fetch("a.pl") -> "A.PL" (albo ConnectionError).
import asyncio


async def fetch_all(urls, fetch):
    """Pobiera wszystkie adresy naraz i zwraca wyniki w kolejności urls.

    await fetch_all(["a.pl", "b.pl"], fetch) -> ["A.PL", "B.PL"]
    TypeError, jeśli urls nie jest listą. Wyjątek z fetch leci dalej.
    """
    # TODO: asyncio.gather(...) z gwiazdką
    pass


async def fetch_report(urls, fetch):
    """Pobiera wszystko naraz; błąd jednego adresu nie przerywa pracy.

    Zwraca krotkę (results, failed): słownik {url: wynik} i listę adresów z błędem (w kolejności urls).
    TypeError, jeśli urls nie jest listą.
    """
    # TODO: gather z return_exceptions=True, potem rozdziel wyniki od wyjątków
    pass


async def fetch_in_batches(urls, fetch, size):
    """Pobiera partiami po size adresów; następna partia rusza, gdy skończy się cała poprzednia.

    Zwraca listę wyników w kolejności urls.
    TypeError dla urls niebędącego listą albo size niebędącego int, ValueError dla size < 1.
    """
    # TODO
    pass
