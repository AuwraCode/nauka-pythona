# Zadanie „Kuchnia” — uzupełnij korutyny oznaczone TODO.
# Umowa kolejki: zamówienie to para (index, dish), a None to strażnik „koniec pracy”.
import asyncio


async def produce(queue, items, workers):
    """Wkłada do kolejki pary (index, item), a na końcu workers strażników None.

    Zwraca liczbę włożonych elementów (bez strażników).
    TypeError dla items niebędącego listą albo workers niebędącego int, ValueError dla workers < 1.
    """
    # TODO
    pass


async def consume(queue, handle, results):
    """Do strażnika None: results[index] = await handle(item). Zwraca liczbę przetworzonych elementów.

    Po każdym get() — także po strażniku — wywołuje queue.task_done().
    """
    # TODO: while True: entry = await queue.get() ...
    pass


async def process_all(items, handle, workers):
    """Uruchamia naraz produce i workers razy consume; zwraca wyniki w kolejności items."""
    # TODO
    pass
