# Rozwiązanie wzorcowe — zadanie „Sprawdzanie stron”.
import asyncio


def check_urls(urls):
    """Wspólna walidacja: urls musi być listą (napis też da się iterować — po literach!)."""
    if not isinstance(urls, list):
        raise TypeError(f"urls musi być listą, a jest typu {type(urls).__name__}")


async def fetch_all(urls, fetch):
    """Pobiera wszystkie adresy naraz i zwraca wyniki w kolejności urls."""
    check_urls(urls)
    # Gwiazdka rozpakowuje korutyny na osobne argumenty. gather uruchamia je współbieżnie
    # i zwraca wyniki w kolejności argumentów — nie w kolejności, w jakiej się skończyły.
    # Wyjątek któregokolwiek pobrania wylatuje z await gather(...).
    return await asyncio.gather(*(fetch(url) for url in urls))


async def fetch_report(urls, fetch):
    """Pobiera wszystko naraz; zwraca ({url: wynik} udanych, [adresy z błędem])."""
    check_urls(urls)
    # return_exceptions=True: wyjątek trafia na listę wyników zamiast przerywać gather.
    outcomes = await asyncio.gather(*(fetch(url) for url in urls), return_exceptions=True)
    results = {}
    failed = []
    for url, outcome in zip(urls, outcomes):  # outcomes ma tę samą kolejność co urls
        if isinstance(outcome, Exception):
            failed.append(url)
        else:
            results[url] = outcome
    return results, failed


async def fetch_in_batches(urls, fetch, size):
    """Pobiera partiami po size adresów; następna partia rusza po zakończeniu poprzedniej."""
    check_urls(urls)
    if not isinstance(size, int):
        raise TypeError(f"size musi być typu int, a jest typu {type(size).__name__}")
    if size < 1:
        raise ValueError("size musi być co najmniej 1")  # dla ujemnego range() nic by nie zwrócił
    results = []
    for start in range(0, len(urls), size):
        batch = urls[start : start + size]
        # await czeka na całą partię — dopiero potem pętla przechodzi do następnej.
        results.extend(await asyncio.gather(*(fetch(url) for url in batch)))
    return results
