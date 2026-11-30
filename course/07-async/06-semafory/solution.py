# Rozwiązanie wzorcowe — zadanie „Miniatury z limitem”.
import asyncio


def check_urls(urls):
    if not isinstance(urls, list):
        raise TypeError(f"urls musi być listą, a jest typu {type(urls).__name__}")


def check_limit(value, name):
    if not isinstance(value, int):
        raise TypeError(f"{name} musi być typu int, a jest typu {type(value).__name__}")
    if value < 1:
        raise ValueError(f"{name} musi być co najmniej 1")  # Semaphore(0) zablokowałby wszystko


async def fetch_or_none(url, fetch):
    """Jedno pobranie; wyjątek zamienia na None, żeby reszta mogła pracować dalej."""
    try:
        return await fetch(url)
    except Exception:  # CancelledError dziedziczy po BaseException, więc anulowanie przechodzi
        return None


def host_of(url):
    return url.split("/")[0]


async def fetch_limited(urls, fetch, limit):
    """Pobiera wszystko, ale naraz najwyżej limit pobrań. Wyniki w kolejności urls."""
    check_urls(urls)
    check_limit(limit, "limit")
    # Jeden semafor, wspólny dla wszystkich pobrań — tworzony przy każdym wywołaniu,
    # bo semafor przywiązuje się do pętli zdarzeń, a każde asyncio.run ma nową.
    semaphore = asyncio.Semaphore(limit)

    async def fetch_one(url):
        async with semaphore:  # czeka na wolne miejsce; zwalnia je także przy wyjątku
            return await fetch_or_none(url, fetch)

    # gather startuje wszystkie korutyny, ale semafor wpuszcza najwyżej limit naraz;
    # gdy jedna skończy, następna wchodzi od razu.
    return await asyncio.gather(*(fetch_one(url) for url in urls))


async def fetch_per_host(urls, fetch, per_host, total):
    """Najwyżej per_host pobrań naraz z jednego hosta i najwyżej total naraz w ogóle."""
    check_urls(urls)
    check_limit(per_host, "per_host")
    check_limit(total, "total")
    overall = asyncio.Semaphore(total)
    hosts = {}
    for url in urls:
        host = host_of(url)
        if host not in hosts:
            hosts[host] = asyncio.Semaphore(per_host)  # osobny limit dla każdego hosta

    async def fetch_one(url):
        # Najpierw miejsce u hosta, dopiero potem miejsce ogólne: czekając na zajęty host,
        # nie blokujemy miejsca ogólnego, z którego mogłyby skorzystać inne hosty.
        async with hosts[host_of(url)]:
            async with overall:
                return await fetch_or_none(url, fetch)

    return await asyncio.gather(*(fetch_one(url) for url in urls))
