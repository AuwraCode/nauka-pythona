# Zadanie „Miniatury z limitem” — uzupełnij korutyny oznaczone TODO.
# Wspólne zasady: wyniki w kolejności urls, wyjątek z fetch -> None w wyniku,
# TypeError dla urls niebędącego listą i limitu niebędącego int, ValueError dla limitu < 1.
import asyncio


async def fetch_limited(urls, fetch, limit):
    """Pobiera wszystkie adresy, ale naraz najwyżej limit pobrań.

    await fetch_limited(["a.pl/1", "a.pl/2"], fetch, 1) -> ["miniatura a.pl/1", "miniatura a.pl/2"]
    """
    # TODO: jeden asyncio.Semaphore(limit) i async with w korutynie dla jednego adresu
    pass


async def fetch_per_host(urls, fetch, per_host, total):
    """Najwyżej per_host pobrań naraz z jednego hosta i najwyżej total naraz w ogóle.

    Host to część adresu przed pierwszym "/". Najpierw miejsce u hosta, potem miejsce ogólne.
    """
    # TODO
    pass
