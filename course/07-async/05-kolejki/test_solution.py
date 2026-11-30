import asyncio

import pytest

from solution import consume, process_all, produce

GUARD = 0.3  # s — każdy scenariusz trwa najwyżej ok. 0.06 s; dłużej czeka tylko kod, który się zawiesił

DISHES = ["zupa", "pierogi", "sałatka", "kotlet", "deser"]
# Czasy gotowania tak dobrane, że dania kończą się w innej kolejności, niż je zamówiono.
TIMES = {"zupa": 0.02, "pierogi": 0.005, "sałatka": 0.01, "kotlet": 0.005, "deser": 0.015}


def run(coro):
    """asyncio.run z limitem czasu — zawieszony kod obleje ten test zamiast blokować wszystkie."""

    async def guarded():
        async with asyncio.timeout(GUARD):
            return await coro

    try:
        return asyncio.run(guarded())
    except TimeoutError:
        pytest.fail(
            f"Scenariusz nie skończył się w {GUARD} s — coś czeka w nieskończoność "
            "(np. konsument bez swojego strażnika None)."
        )


class Kitchen:
    """Udawany kucharz: handle(dish) gotuje chwilę i zwraca "gotowe: <danie>".

    Liczy, ile dań gotuje się naraz (`running`, największa wartość w `peak`),
    i zapisuje, co ugotowano (`cooked`).
    """

    def __init__(self, times=None):
        self.times = times or {}
        self.running = 0
        self.peak = 0
        self.cooked = []

    async def handle(self, dish):
        self.running += 1
        self.peak = max(self.peak, self.running)
        await asyncio.sleep(self.times.get(dish, 0.005))
        self.running -= 1
        self.cooked.append(dish)
        return f"gotowe: {dish}"


# --- produce ---


async def produce_and_drain(items, workers):
    """Wywołuje produce na nowej kolejce i zwraca (wynik produce, zawartość kolejki)."""
    queue = asyncio.Queue()
    count = await produce(queue, items, workers)
    contents = []
    while not queue.empty():
        contents.append(queue.get_nowait())
    return count, contents


@pytest.mark.parametrize(
    ("items", "workers", "expected_contents"),
    [
        (["zupa", "pierogi"], 2, [(0, "zupa"), (1, "pierogi"), None, None]),
        (["kotlet"], 1, [(0, "kotlet"), None]),
        (["zupa", "pierogi", "deser"], 1, [(0, "zupa"), (1, "pierogi"), (2, "deser"), None]),
        ([], 3, [None, None, None]),  # nic do ugotowania, ale kucharze i tak muszą skończyć
    ],
)
def test_produce_puts_pairs_and_sentinels(items, workers, expected_contents):
    count, contents = run(produce_and_drain(items, workers))
    assert contents == expected_contents, (
        f"produce(queue, {items!r}, {workers}) — zawartość kolejki powinno zwrócić {expected_contents!r}, "
        f"a zwróciło {contents!r}"
    )
    assert count == len(items), f"produce(queue, {items!r}, {workers}) powinno zwrócić {len(items)!r}, a zwróciło {count!r}"


@pytest.mark.parametrize(
    ("items", "workers", "error"),
    [
        (None, 2, TypeError),
        ("zupa", 2, TypeError),
        (["zupa"], 0, ValueError),
        (["zupa"], -1, ValueError),
        (["zupa"], "2", TypeError),
        (["zupa"], 2.0, TypeError),
        (["zupa"], None, TypeError),
    ],
)
def test_produce_rejects_bad_arguments(items, workers, error):
    queue = asyncio.Queue()
    with pytest.raises(error):
        run(produce(queue, items, workers))
    size = queue.qsize()  # błąd ma polecieć, zanim cokolwiek trafi do kolejki
    assert size == 0, f"produce(queue, {items!r}, {workers!r}) — elementy w kolejce powinno zwrócić 0, a zwróciło {size!r}"


# --- consume ---


async def consume_prefilled(entries, size):
    """Wkłada entries do nowej kolejki i uruchamia consume. Zwraca (wynik, results, ile zostało w kolejce)."""
    queue = asyncio.Queue()
    for entry in entries:
        queue.put_nowait(entry)
    results = [None] * size
    count = await consume(queue, Kitchen().handle, results)
    return count, results, queue.qsize()


@pytest.mark.parametrize(
    ("entries", "size", "expected_count", "expected_results"),
    [
        ([(0, "zupa"), (1, "pierogi"), None], 2, 2, ["gotowe: zupa", "gotowe: pierogi"]),
        ([(1, "pierogi"), (0, "zupa"), None], 2, 2, ["gotowe: zupa", "gotowe: pierogi"]),  # wynik trafia pod swój indeks
        ([(2, "deser"), None], 3, 1, [None, None, "gotowe: deser"]),
        ([None], 0, 0, []),  # od razu strażnik
    ],
)
def test_consume_processes_until_sentinel(entries, size, expected_count, expected_results):
    count, results, _ = run(consume_prefilled(entries, size))
    assert count == expected_count, (
        f"consume(kolejka z {entries!r}, handle, results) powinno zwrócić {expected_count!r}, a zwróciło {count!r}"
    )
    assert results == expected_results, (
        f"consume(kolejka z {entries!r}, handle, results) — zawartość results powinno zwrócić "
        f"{expected_results!r}, a zwróciło {results!r}"
    )


def test_consume_stops_at_sentinel_and_leaves_the_rest():
    entries = [(0, "zupa"), None, (1, "pierogi")]
    result = run(consume_prefilled(entries, 2))
    expected = (1, ["gotowe: zupa", None], 1)  # pierogi zostają w kolejce dla innego konsumenta
    assert result == expected, (
        f"consume(kolejka z {entries!r}, handle, results) — (wynik, results, elementy w kolejce) "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


async def consume_then_join(entries, size):
    """Po consume sprawdza, czy queue.join() od razu wraca (czyli czy było task_done po każdym get)."""
    queue = asyncio.Queue()
    for entry in entries:
        queue.put_nowait(entry)
    await consume(queue, Kitchen().handle, [None] * size)
    try:
        await asyncio.wait_for(queue.join(), 0.1)
    except TimeoutError:
        return False
    return True


@pytest.mark.parametrize(
    ("entries", "size"),
    [([(0, "zupa"), (1, "pierogi"), None], 2), ([None], 0)],
)
def test_consume_calls_task_done_for_every_get(entries, size):
    result = run(consume_then_join(entries, size))
    assert result is True, (
        f"consume(kolejka z {entries!r}, handle, results), a potem queue.join() — czy join od razu wraca "
        f"powinno zwrócić True, a zwróciło {result!r}"
    )


async def consume_from_slow_producer():
    """Konsument startuje na pustej kolejce; dania dochodzą później."""
    queue = asyncio.Queue()
    results = [None, None]
    task = asyncio.create_task(consume(queue, Kitchen().handle, results))
    await asyncio.sleep(0.02)  # konsument czeka na pustej kolejce
    await queue.put((0, "zupa"))
    await asyncio.sleep(0.02)
    await queue.put((1, "pierogi"))
    await queue.put(None)
    count = await task
    return count, results


def test_consume_waits_for_items_on_empty_queue():
    result = run(consume_from_slow_producer())
    expected = (2, ["gotowe: zupa", "gotowe: pierogi"])
    assert result == expected, (
        f"consume na pustej kolejce, do której dania dochodzą później — (wynik, results) "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


# --- process_all ---


@pytest.mark.parametrize("workers", [1, 2, 3, 10])
def test_process_all_returns_results_in_order(workers):
    kitchen = Kitchen(TIMES)
    result = run(process_all(DISHES, kitchen.handle, workers))
    expected = [f"gotowe: {dish}" for dish in DISHES]
    assert result == expected, (
        f"process_all({DISHES!r}, handle, {workers}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(("workers", "expected"), [(1, 1), (2, 2), (3, 3), (8, 5)])
def test_process_all_cooks_with_all_workers(workers, expected):
    kitchen = Kitchen(TIMES)
    run(process_all(DISHES, kitchen.handle, workers))
    result = kitchen.peak  # 5 dań: więcej niż 5 naraz się nie da
    assert result == expected, (
        f"process_all({DISHES!r}, handle, {workers}) — najwięcej dań gotowanych naraz "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_process_all_cooks_every_dish_once():
    kitchen = Kitchen(TIMES)
    run(process_all(DISHES, kitchen.handle, 2))
    result = sorted(kitchen.cooked)
    expected = sorted(DISHES)
    assert result == expected, (
        f"process_all({DISHES!r}, handle, 2) — ugotowane dania (posortowane) powinno zwrócić {expected!r}, "
        f"a zwróciło {result!r}"
    )


@pytest.mark.parametrize("workers", [1, 3])
def test_process_all_empty_list(workers):
    result = run(process_all([], Kitchen().handle, workers))
    assert result == [], f"process_all([], handle, {workers}) powinno zwrócić [], a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("items", "workers", "error"),
    [(None, 2, TypeError), ("zupa", 2, TypeError), (DISHES, 0, ValueError), (DISHES, "2", TypeError)],
)
def test_process_all_rejects_bad_arguments(items, workers, error):
    with pytest.raises(error):
        run(process_all(items, Kitchen().handle, workers))
