# Zadanie „Pobieranie w tle” — uzupełnij korutyny oznaczone TODO.
import asyncio


async def download(parts, fetch_part, saved):
    """Pobiera części po kolei i od razu dopisuje je do listy saved. Zwraca liczbę części.

    Przy anulowaniu czyści saved i przepuszcza CancelledError. TypeError, jeśli parts nie jest listą.
    """
    # TODO: pętla z await fetch_part(part) w try / except asyncio.CancelledError
    pass


async def with_heartbeat(work, beat, interval):
    """Wykonuje await work(), a w tle woła await beat() od razu i potem co interval sekund.

    Zwraca wynik work(). Po zakończeniu pracy (także wyjątkiem) zatrzymuje sygnały.
    TypeError dla interval niebędącego liczbą, ValueError dla interval <= 0.
    """
    # TODO: asyncio.create_task(...) na pętlę z sygnałami, a w finally: cancel()
    pass


async def first_response(urls, fetch):
    """Zwraca krotkę (url, wynik) pobrania, które skończy się pierwsze; pozostałe anuluje.

    ValueError dla pustej listy, TypeError, jeśli urls nie jest listą.
    """
    # TODO: zadania dla wszystkich adresów, asyncio.wait(..., return_when=asyncio.FIRST_COMPLETED)
    pass
