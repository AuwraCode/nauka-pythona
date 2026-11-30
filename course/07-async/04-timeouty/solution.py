# Rozwiązanie wzorcowe — zadanie „Niecierpliwy klient”.
import asyncio


def check_seconds(value, name):
    """Limit czasu musi być dodatnią liczbą sekund."""
    if not isinstance(value, (int, float)):
        raise TypeError(f"{name} musi być liczbą, a jest typu {type(value).__name__}")
    if value <= 0:
        raise ValueError(f"{name} musi być dodatni")


async def fetch_or_default(url, fetch, timeout, default=None):
    """Zwraca odpowiedź, jeśli przyjdzie w ciągu timeout sekund, a w przeciwnym razie default."""
    check_seconds(timeout, "timeout")
    try:
        # Po przekroczeniu limitu wait_for anuluje pobieranie i zgłasza TimeoutError.
        return await asyncio.wait_for(fetch(url), timeout)
    except TimeoutError:  # tylko przekroczenie czasu — ConnectionError i inne lecą dalej
        return default


async def fetch_with_retries(url, fetch, timeout, attempts):
    """Najwyżej attempts prób, każda z własnym limitem timeout. Zwraca pierwszą udaną odpowiedź."""
    check_seconds(timeout, "timeout")
    if not isinstance(attempts, int):
        raise TypeError(f"attempts musi być typu int, a jest typu {type(attempts).__name__}")
    if attempts < 1:
        raise ValueError("attempts musi być co najmniej 1")
    for _ in range(attempts):
        try:
            # fetch(url) za każdym razem tworzy nową korutynę — zużytej nie da się uruchomić ponownie.
            return await asyncio.wait_for(fetch(url), timeout)
        except TimeoutError:
            continue  # ta próba nie zdążyła — następna
    raise TimeoutError(f"{url}: brak odpowiedzi w {attempts} próbach")


async def fetch_until_deadline(urls, fetch, deadline):
    """Pobiera po kolei, z jednym limitem na wszystko. Zwraca ({url: odpowiedź}, [pominięte])."""
    if not isinstance(urls, list):
        raise TypeError(f"urls musi być listą, a jest typu {type(urls).__name__}")
    check_seconds(deadline, "deadline")
    results = {}
    try:
        async with asyncio.timeout(deadline):  # jeden limit dla całego bloku
            for url in urls:
                results[url] = await fetch(url)  # zapisujemy na bieżąco — przetrwa przerwanie
    except TimeoutError:  # łapiemy na zewnątrz bloku: w środku wybucha CancelledError
        pass
    skipped = [url for url in urls if url not in results]
    return results, skipped
