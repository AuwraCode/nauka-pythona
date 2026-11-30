import asyncio

import pytest

from solution import fetch_or_default, fetch_until_deadline, fetch_with_retries

SLOW = 0.5  # „wolny serwer” — każdy limit w testach jest dużo krótszy
FAST = 0.001


class FakeServer:
    """Udawany serwer: odpowiada po `delays[url]` sekundach (domyślnie FAST).

    Zapisuje wszystkie zapytania (`calls`) i te przerwane przez anulowanie (`cancelled`).
    """

    def __init__(self, delays=None, broken=()):
        self.delays = delays or {}
        self.broken = set(broken)
        self.calls = []
        self.cancelled = []

    async def fetch(self, url):
        self.calls.append(url)
        try:
            await asyncio.sleep(self.delays.get(url, FAST))
        except asyncio.CancelledError:
            self.cancelled.append(url)
            raise
        if url in self.broken:
            raise ConnectionError(f"{url}: brak połączenia")
        return f"odpowiedź {url}"


class FlakyServer:
    """Przy pierwszych `slow_calls` zapytaniach odpowiada wolno (SLOW), potem szybko.

    Liczy zapytania (`calls`) i zapisuje numery prób przerwanych przez anulowanie (`cancelled`).
    """

    def __init__(self, slow_calls):
        self.slow_calls = slow_calls
        self.calls = 0
        self.cancelled = []

    async def fetch(self, url):
        self.calls += 1
        attempt = self.calls
        try:
            await asyncio.sleep(SLOW if attempt <= self.slow_calls else FAST)
        except asyncio.CancelledError:
            self.cancelled.append(attempt)
            raise
        return f"odpowiedź {url} (próba {attempt})"


async def then_snapshot(coro, server):
    """Czeka na korutynę i po chwili zapisuje, co przerwano — jeszcze w trakcie asyncio.run,
    bo na koniec asyncio.run samo anuluje wszystko, co zostało."""
    result = await coro
    await asyncio.sleep(0.01)
    return result, list(server.cancelled)


# --- fetch_or_default ---


def test_fetch_or_default_returns_fast_response():
    server = FakeServer()
    result = asyncio.run(fetch_or_default("a.pl", server.fetch, 0.1))
    expected = "odpowiedź a.pl"
    assert result == expected, f"fetch_or_default('a.pl', fetch, 0.1) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("default", ["brak", 0, ["pusto"]])
def test_fetch_or_default_returns_default_when_too_slow(default):
    server = FakeServer({"a.pl": SLOW})
    result = asyncio.run(fetch_or_default("a.pl", server.fetch, 0.02, default))
    assert result == default, (
        f"fetch_or_default('a.pl', fetch, 0.02, {default!r}) przy wolnym serwerze "
        f"powinno zwrócić {default!r}, a zwróciło {result!r}"
    )


def test_fetch_or_default_cancels_slow_fetch():
    server = FakeServer({"a.pl": SLOW})
    # Bez argumentu default wynikiem jest None, a przerwane pobranie ma zostać anulowane.
    result = asyncio.run(then_snapshot(fetch_or_default("a.pl", server.fetch, 0.02), server))
    expected = (None, ["a.pl"])
    assert result == expected, (
        f"fetch_or_default('a.pl', fetch, 0.02) — (wynik, anulowane pobrania) "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_fetch_or_default_propagates_other_errors():
    server = FakeServer(broken={"a.pl"})
    with pytest.raises(ConnectionError):
        asyncio.run(fetch_or_default("a.pl", server.fetch, 0.1, "brak"))


@pytest.mark.parametrize(("timeout", "error"), [(0, ValueError), (-1, ValueError), (None, TypeError), ("1", TypeError)])
def test_fetch_or_default_rejects_bad_timeout(timeout, error):
    with pytest.raises(error):
        asyncio.run(fetch_or_default("a.pl", FakeServer().fetch, timeout))


# --- fetch_with_retries ---


@pytest.mark.parametrize(
    ("slow_calls", "attempts", "expected", "expected_calls"),
    [
        (0, 3, "odpowiedź a.pl (próba 1)", 1),  # od razu się udało
        (1, 3, "odpowiedź a.pl (próba 2)", 2),
        (2, 3, "odpowiedź a.pl (próba 3)", 3),  # udało się w ostatniej próbie
        (2, 5, "odpowiedź a.pl (próba 3)", 3),  # po sukcesie nie próbujemy dalej
    ],
)
def test_fetch_with_retries(slow_calls, attempts, expected, expected_calls):
    server = FlakyServer(slow_calls)
    result = asyncio.run(fetch_with_retries("a.pl", server.fetch, 0.02, attempts))
    assert result == expected, (
        f"fetch_with_retries('a.pl', fetch, 0.02, {attempts}) przy {slow_calls} wolnych odpowiedziach "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )
    calls = server.calls
    assert calls == expected_calls, (
        f"fetch_with_retries('a.pl', fetch, 0.02, {attempts}) — liczba zapytań "
        f"powinno zwrócić {expected_calls!r}, a zwróciło {calls!r}"
    )


@pytest.mark.parametrize(("slow_calls", "attempts"), [(3, 3), (1, 1), (5, 2)])
def test_fetch_with_retries_raises_timeout_when_all_attempts_fail(slow_calls, attempts):
    server = FlakyServer(slow_calls)
    with pytest.raises(TimeoutError):
        asyncio.run(fetch_with_retries("a.pl", server.fetch, 0.02, attempts))
    assert server.calls == attempts, (
        f"fetch_with_retries('a.pl', fetch, 0.02, {attempts}) — liczba zapytań "
        f"powinno zwrócić {attempts!r}, a zwróciło {server.calls!r}"
    )


def test_fetch_with_retries_cancels_slow_attempts():
    server = FlakyServer(2)
    result = asyncio.run(then_snapshot(fetch_with_retries("a.pl", server.fetch, 0.02, 3), server))
    expected = ("odpowiedź a.pl (próba 3)", [1, 2])  # dwie wolne próby przerwane
    assert result == expected, (
        f"fetch_with_retries('a.pl', fetch, 0.02, 3) — (wynik, anulowane próby) "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_fetch_with_retries_does_not_retry_other_errors():
    server = FakeServer(broken={"a.pl"})
    with pytest.raises(ConnectionError):
        asyncio.run(fetch_with_retries("a.pl", server.fetch, 0.1, 3))
    assert server.calls == ["a.pl"], (
        f"fetch_with_retries('a.pl', fetch, 0.1, 3) przy ConnectionError — zapytania "
        f"powinno zwrócić ['a.pl'], a zwróciło {server.calls!r}"
    )


@pytest.mark.parametrize(
    ("timeout", "attempts", "error"),
    [
        (0.1, 0, ValueError),
        (0.1, -2, ValueError),
        (0.1, "3", TypeError),
        (0.1, 2.5, TypeError),
        (0.1, None, TypeError),
        (0, 3, ValueError),
        (None, 3, TypeError),
    ],
)
def test_fetch_with_retries_rejects_bad_arguments(timeout, attempts, error):
    with pytest.raises(error):
        asyncio.run(fetch_with_retries("a.pl", FakeServer().fetch, timeout, attempts))


# --- fetch_until_deadline ---

URLS = ["a.pl", "b.pl", "c.pl", "d.pl"]


@pytest.mark.parametrize(
    ("delays", "deadline", "expected"),
    [
        (
            {"c.pl": SLOW},  # trzeci serwer jest wolny
            0.1,
            ({"a.pl": "odpowiedź a.pl", "b.pl": "odpowiedź b.pl"}, ["c.pl", "d.pl"]),
        ),
        (
            {},  # wszystkie szybkie
            0.1,
            ({url: f"odpowiedź {url}" for url in URLS}, []),
        ),
        (
            {"a.pl": SLOW},  # już pierwszy nie zdąży
            0.05,
            ({}, URLS),
        ),
        (
            # Każdy z osobna zdążyłby w 0.1 s, ale razem: 0.03 + 0.03 + 0.08 > 0.1 — limit jest wspólny.
            {"a.pl": 0.03, "b.pl": 0.03, "c.pl": 0.08},
            0.1,
            ({"a.pl": "odpowiedź a.pl", "b.pl": "odpowiedź b.pl"}, ["c.pl", "d.pl"]),
        ),
    ],
)
def test_fetch_until_deadline(delays, deadline, expected):
    server = FakeServer(delays)
    result = asyncio.run(fetch_until_deadline(URLS, server.fetch, deadline))
    assert result == expected, (
        f"fetch_until_deadline({URLS!r}, fetch, {deadline}) przy czasach {delays!r} "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_fetch_until_deadline_fetches_one_by_one_and_stops():
    server = FakeServer({"c.pl": SLOW})
    asyncio.run(fetch_until_deadline(URLS, server.fetch, 0.1))
    result = server.calls
    expected = ["a.pl", "b.pl", "c.pl"]  # po kolei, a d.pl już nie startuje
    assert result == expected, (
        f"fetch_until_deadline({URLS!r}, fetch, 0.1) — zapytania powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_fetch_until_deadline_cancels_interrupted_fetch():
    server = FakeServer({"c.pl": SLOW})
    _, result = asyncio.run(then_snapshot(fetch_until_deadline(URLS, server.fetch, 0.1), server))
    expected = ["c.pl"]
    assert result == expected, (
        f"fetch_until_deadline({URLS!r}, fetch, 0.1) — anulowane pobrania powinno zwrócić {expected!r}, "
        f"a zwróciło {result!r}"
    )


def test_fetch_until_deadline_empty_list():
    result = asyncio.run(fetch_until_deadline([], FakeServer().fetch, 0.1))
    assert result == ({}, []), f"fetch_until_deadline([], fetch, 0.1) powinno zwrócić ({{}}, []), a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("urls", "deadline", "error"),
    [(None, 0.1, TypeError), ("a.pl", 0.1, TypeError), (URLS, 0, ValueError), (URLS, "1", TypeError)],
)
def test_fetch_until_deadline_rejects_bad_arguments(urls, deadline, error):
    with pytest.raises(error):
        asyncio.run(fetch_until_deadline(urls, FakeServer().fetch, deadline))
