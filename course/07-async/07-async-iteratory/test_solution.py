import asyncio

import pytest

from solution import batched, paginate, take

GUARD = 0.5  # s — każdy scenariusz trwa najwyżej kilka ms; dłużej czeka tylko kod, który się zapętlił
PAGES = [[1, 2], [3, 4], [5, 6]]


def run(coro):
    """asyncio.run z limitem czasu — zapętlony generator obleje ten test zamiast blokować wszystkie."""

    async def guarded():
        async with asyncio.timeout(GUARD):
            return await coro

    try:
        return asyncio.run(guarded())
    except TimeoutError:
        pytest.fail(
            f"Scenariusz nie skończył się w {GUARD} s — generator chyba nigdy się nie kończy "
            "(np. paginate nie przestaje na pustej stronie)."
        )


class FakeApi:
    """Udawane API z paginacją: fetch_page(n) zwraca listę elementów n-tej strony (od 1).

    Strona za ostatnią jest pusta. W `requested` zapisuje numery pobranych stron.
    """

    def __init__(self, pages, broken_page=None):
        self.pages = pages
        self.broken_page = broken_page
        self.requested = []

    async def fetch_page(self, number):
        self.requested.append(number)
        await asyncio.sleep(0.001)
        if number == self.broken_page:
            raise ConnectionError(f"strona {number}: brak połączenia")
        if number > len(self.pages):
            return []
        return list(self.pages[number - 1])


async def numbers(count, pulled):
    """Asynchroniczne źródło liczb 1, 2, …, count. Każdą wydaną liczbę zapisuje w `pulled`."""
    for number in range(1, count + 1):
        await asyncio.sleep(0)
        pulled.append(number)
        yield number


async def empty_source(asked):
    """Puste asynchroniczne źródło. Zapisuje w `asked`, że ktoś poprosił je o element."""
    asked.append("prośba o element")
    await asyncio.sleep(0)
    return
    yield


async def collect(source):
    """Wszystkie elementy asynchronicznego źródła jako lista."""
    return [item async for item in source]


async def first_items(source, k):
    """Najwyżej k pierwszych elementów — potem przerywa async for."""
    items = []
    async for item in source:
        items.append(item)
        if len(items) == k:
            break
    return items


# --- paginate ---


@pytest.mark.parametrize(
    ("pages", "expected"),
    [
        ([[1, 2], [3], [4, 5, 6]], [1, 2, 3, 4, 5, 6]),
        ([["a"]], ["a"]),
        ([[0, None], [False]], [0, None, False]),  # fałszywe elementy to wciąż elementy
    ],
)
def test_paginate_yields_all_items(pages, expected):
    result = run(collect(paginate(FakeApi(pages).fetch_page)))
    assert result == expected, (
        f"paginate(fetch_page) dla stron {pages!r} — wszystkie elementy powinno zwrócić {expected!r}, "
        f"a zwróciło {result!r}"
    )


def test_paginate_requests_pages_until_empty():
    pages = [[1, 2], [3], [4, 5, 6]]
    api = FakeApi(pages)
    run(collect(paginate(api.fetch_page)))
    result = api.requested
    expected = [1, 2, 3, 4]  # strona 4 jest pusta — koniec
    assert result == expected, (
        f"paginate(fetch_page) dla stron {pages!r} — pobrane strony powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_paginate_empty_first_page():
    api = FakeApi([])
    items = run(collect(paginate(api.fetch_page)))
    result = (items, api.requested)
    expected = ([], [1])  # strona 1 jest pusta: żadnych elementów, żadnych dalszych stron
    assert result == expected, (
        f"paginate(fetch_page) bez danych — (elementy, pobrane strony) powinno zwrócić {expected!r}, "
        f"a zwróciło {result!r}"
    )


def test_paginate_stops_at_first_empty_page():
    pages = [[1], [], [2]]
    api = FakeApi(pages)
    items = run(collect(paginate(api.fetch_page)))
    result = (items, api.requested)
    expected = ([1], [1, 2])  # strony 3 już nie pobieramy
    assert result == expected, (
        f"paginate(fetch_page) dla stron {pages!r} — (elementy, pobrane strony) powinno zwrócić {expected!r}, "
        f"a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("k", "expected_requested"),
    [
        (1, [1]),
        (2, [1]),  # dwa elementy mieszczą się na stronie 1 — strona 2 nie jest potrzebna
        (3, [1, 2]),
        (5, [1, 2, 3]),
    ],
)
def test_paginate_fetches_pages_lazily(k, expected_requested):
    api = FakeApi(PAGES)
    items = run(first_items(paginate(api.fetch_page), k))
    result = (items, api.requested)
    expected = (list(range(1, k + 1)), expected_requested)
    assert result == expected, (
        f"paginate(fetch_page) dla stron {PAGES!r}, gdy konsument bierze {k} element(y) — "
        f"(elementy, pobrane strony) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_paginate_propagates_fetch_errors():
    api = FakeApi([[1, 2], [3]], broken_page=2)
    received = []

    async def consume():
        async for item in paginate(api.fetch_page):
            received.append(item)

    with pytest.raises(ConnectionError):
        run(consume())
    assert received == [1, 2], (
        f"paginate(fetch_page) z błędem na stronie 2 — elementy przed błędem powinno zwrócić [1, 2], "
        f"a zwróciło {received!r}"
    )


@pytest.mark.parametrize("page", [None, "abc", (1, 2)])
def test_paginate_rejects_non_list_page(page):
    async def fetch_page(number):
        await asyncio.sleep(0)
        return page if number == 1 else []  # zła jest tylko strona 1

    with pytest.raises(TypeError):
        run(collect(paginate(fetch_page)))


# --- take ---


@pytest.mark.parametrize(
    ("n", "expected"),
    [(3, [1, 2, 3]), (1, [1]), (5, [1, 2, 3, 4, 5]), (10, [1, 2, 3, 4, 5]), (0, [])],
)
def test_take(n, expected):
    result = run(take(numbers(5, []), n))
    assert result == expected, f"take(numbers(5), {n}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("n", "expected_pulled"),
    [(2, [1, 2]), (0, []), (5, [1, 2, 3, 4, 5]), (10, [1, 2, 3, 4, 5])],
)
def test_take_pulls_only_what_it_needs(n, expected_pulled):
    pulled = []
    items = run(take(numbers(5, pulled), n))
    result = (items, pulled)
    expected = (expected_pulled, expected_pulled)  # wynik i to, co źródło wydało, to te same liczby
    assert result == expected, (
        f"take(numbers(5), {n}) — (wynik, elementy wydane przez źródło) powinno zwrócić {expected!r}, "
        f"a zwróciło {result!r}"
    )


@pytest.mark.parametrize(("n", "error"), [(-1, ValueError), ("2", TypeError), (2.5, TypeError), (None, TypeError)])
def test_take_rejects_bad_n(n, error):
    with pytest.raises(error):
        run(take(numbers(5, []), n))


@pytest.mark.parametrize("source", [[1, 2, 3], None])
def test_take_rejects_non_async_source(source):
    # Zwykłej listy nie da się przejść przez async for — Python sam zgłasza TypeError.
    with pytest.raises(TypeError):
        run(take(source, 2))


# --- batched ---


@pytest.mark.parametrize(
    ("size", "expected"),
    [
        (3, [[1, 2, 3], [4, 5, 6], [7]]),
        (2, [[1, 2], [3, 4], [5, 6], [7]]),
        (1, [[1], [2], [3], [4], [5], [6], [7]]),
        (7, [[1, 2, 3, 4, 5, 6, 7]]),
        (10, [[1, 2, 3, 4, 5, 6, 7]]),
    ],
)
def test_batched(size, expected):
    result = run(collect(batched(numbers(7, []), size)))
    assert result == expected, f"batched(numbers(7), {size}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_batched_empty_source():
    asked = []
    batches = run(collect(batched(empty_source(asked), 3)))
    result = (batches, asked)
    expected = ([], ["prośba o element"])  # batched pyta źródło, ale nie dostaje nic — więc nic nie oddaje
    assert result == expected, (
        f"batched(puste źródło, 3) — (paczki, prośby do źródła) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(("size", "expected_pulled"), [(2, [1, 2]), (3, [1, 2, 3])])
def test_batched_yields_each_batch_right_away(size, expected_pulled):
    pulled = []
    batches = run(first_items(batched(numbers(7, pulled), size), 1))
    result = (batches, pulled)
    expected = ([expected_pulled], expected_pulled)  # pierwsza paczka bez czytania reszty źródła
    assert result == expected, (
        f"batched(numbers(7), {size}) — (pierwsza paczka, elementy wydane przez źródło) "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(("size", "error"), [(0, ValueError), (-2, ValueError), ("3", TypeError), (1.5, TypeError), (None, TypeError)])
def test_batched_rejects_bad_size(size, error):
    # W generatorze błąd leci przy pobraniu pierwszego elementu — dlatego zbieramy wynik.
    with pytest.raises(error):
        run(collect(batched(numbers(7, []), size)))
