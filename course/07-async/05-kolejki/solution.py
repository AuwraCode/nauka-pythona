# Rozwiązanie wzorcowe — zadanie „Kuchnia”.
import asyncio


def check_items_and_workers(items, workers):
    """Wspólna walidacja dla produce i process_all."""
    if not isinstance(items, list):
        raise TypeError(f"items musi być listą, a jest typu {type(items).__name__}")
    if not isinstance(workers, int):
        raise TypeError(f"workers musi być typu int, a jest typu {type(workers).__name__}")
    if workers < 1:
        raise ValueError("workers musi być co najmniej 1")


async def produce(queue, items, workers):
    """Wkłada do kolejki pary (index, item), a na końcu workers strażników None."""
    check_items_and_workers(items, workers)  # zanim cokolwiek trafi do kolejki
    for index, item in enumerate(items):
        await queue.put((index, item))
    for _ in range(workers):
        await queue.put(None)  # jeden strażnik na każdego konsumenta
    return len(items)


async def consume(queue, handle, results):
    """Przetwarza pary z kolejki aż do strażnika None. Zwraca liczbę przetworzonych elementów."""
    processed = 0
    while True:
        entry = await queue.get()  # pusta kolejka? czekamy, aż ktoś coś włoży
        if entry is None:  # strażnik: koniec pracy tego konsumenta
            queue.task_done()  # strażnik też został wyjęty z kolejki
            return processed
        index, item = entry
        results[index] = await handle(item)  # indeks pilnuje kolejności wyników
        queue.task_done()
        processed += 1


async def process_all(items, handle, workers):
    """Jeden producent i workers konsumentów; zwraca wyniki w kolejności items."""
    check_items_and_workers(items, workers)
    queue = asyncio.Queue()
    results = [None] * len(items)
    # Producent i konsumenci działają naraz; gather czeka, aż wszyscy skończą —
    # konsumenci kończą, bo każdy dostaje swojego strażnika.
    await asyncio.gather(
        produce(queue, items, workers),
        *(consume(queue, handle, results) for _ in range(workers)),
    )
    return results
