import asyncio

import pytest

from solution import fetch_all, fetch_in_batches, fetch_report

URLS = ["a.pl", "b.pl", "c.pl", "d.pl", "e.pl"]
# Czasy odpowiedzi tak dobrane, że adresy kończą się w innej kolejności, niż startują.
DELAYS = {"a.pl": 0.02, "b.pl": 0.005, "c.pl": 0.01, "d.pl": 0.005, "e.pl": 0.015}


class FakeWeb:
    """Udawana sieć: fetch(url) chwilę czeka i zwraca treść strony — adres wielkimi literami.

    Adresy z `broken` zgłaszają ConnectionError. W `events` zapisuje ("start", url) i ("end", url).
    """

    def __init__(self, delays=None, broken=()):
        self.delays = delays or {}
        self.broken = set(broken)
        self.events = []

    async def fetch(self, url):
        self.events.append(("start", url))
        await asyncio.sleep(self.delays.get(url, 0.005))
        self.events.append(("end", url))
        if url in self.broken:
            raise ConnectionError(f"{url}: brak połączenia")
        return url.upper()

    def ended_before_each_start(self):
        """Dla każdego startu (po kolei): ile pobrań skończyło się wcześniej.

        Wszystko naraz -> same zera: [0, 0, 0]. Po kolei, jedno po drugim -> [0, 1, 2].
        """
        counts = []
        ended = 0
        for kind, _ in self.events:
            if kind == "end":
                ended += 1
            else:
                counts.append(ended)
        return counts

    def started(self):
        return [url for kind, url in self.events if kind == "start"]


@pytest.mark.parametrize(
    "urls",
    [
        ["a.pl", "b.pl", "c.pl"],  # b.pl kończy pierwszy, a.pl ostatni
        URLS,
        ["e.pl"],
    ],
)
def test_fetch_all_keeps_url_order(urls):
    web = FakeWeb(DELAYS)
    result = asyncio.run(fetch_all(urls, web.fetch))
    expected = [url.upper() for url in urls]
    assert result == expected, f"fetch_all({urls!r}, fetch) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_fetch_all_runs_concurrently():
    web = FakeWeb(DELAYS)
    asyncio.run(fetch_all(URLS, web.fetch))
    result = web.ended_before_each_start()
    expected = [0, 0, 0, 0, 0]  # każde pobranie startuje, zanim jakiekolwiek się skończy
    assert result == expected, (
        f"fetch_all({URLS!r}, fetch) — ile pobrań skończyło się przed startem kolejnych "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_fetch_all_empty_list():
    result = asyncio.run(fetch_all([], FakeWeb().fetch))
    assert result == [], f"fetch_all([], fetch) powinno zwrócić [], a zwróciło {result!r}"


@pytest.mark.parametrize("urls", [None, "a.pl"])
def test_fetch_all_rejects_non_list(urls):
    with pytest.raises(TypeError):
        asyncio.run(fetch_all(urls, FakeWeb().fetch))


def test_fetch_all_propagates_errors():
    web = FakeWeb(broken={"b.pl"})
    with pytest.raises(ConnectionError):
        asyncio.run(fetch_all(["a.pl", "b.pl", "c.pl"], web.fetch))


@pytest.mark.parametrize(
    ("urls", "broken", "expected"),
    [
        (
            ["a.pl", "b.pl", "c.pl", "d.pl"],
            {"b.pl", "d.pl"},
            ({"a.pl": "A.PL", "c.pl": "C.PL"}, ["b.pl", "d.pl"]),
        ),
        (
            ["a.pl", "b.pl", "c.pl"],
            {"a.pl", "c.pl"},  # c.pl odpowiada szybciej niż a.pl, ale lista idzie w kolejności urls
            ({"b.pl": "B.PL"}, ["a.pl", "c.pl"]),
        ),
        (["a.pl", "b.pl"], set(), ({"a.pl": "A.PL", "b.pl": "B.PL"}, [])),
        (["a.pl", "e.pl"], {"a.pl", "e.pl"}, ({}, ["a.pl", "e.pl"])),
        ([], set(), ({}, [])),
    ],
)
def test_fetch_report(urls, broken, expected):
    web = FakeWeb(DELAYS, broken)
    result = asyncio.run(fetch_report(urls, web.fetch))
    assert result == expected, (
        f"fetch_report({urls!r}, fetch) przy niedziałających {sorted(broken)!r} "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_fetch_report_runs_concurrently():
    web = FakeWeb(DELAYS, broken={"c.pl"})
    asyncio.run(fetch_report(URLS, web.fetch))
    result = web.ended_before_each_start()
    expected = [0, 0, 0, 0, 0]
    assert result == expected, (
        f"fetch_report({URLS!r}, fetch) — ile pobrań skończyło się przed startem kolejnych "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("urls", [None, "a.pl"])
def test_fetch_report_rejects_non_list(urls):
    with pytest.raises(TypeError):
        asyncio.run(fetch_report(urls, FakeWeb().fetch))


@pytest.mark.parametrize("size", [1, 2, 3, 5, 10])
def test_fetch_in_batches_results(size):
    web = FakeWeb(DELAYS)
    result = asyncio.run(fetch_in_batches(URLS, web.fetch, size))
    expected = [url.upper() for url in URLS]
    assert result == expected, (
        f"fetch_in_batches({URLS!r}, fetch, {size}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("size", "expected"),
    [
        (2, [0, 0, 2, 2, 4]),  # partie [a, b], [c, d], [e]
        (3, [0, 0, 0, 3, 3]),  # partie [a, b, c], [d, e]
        (1, [0, 1, 2, 3, 4]),  # po jednym — każde czeka na poprzednie
        (5, [0, 0, 0, 0, 0]),  # jedna partia — wszystko naraz
        (10, [0, 0, 0, 0, 0]),
    ],
)
def test_fetch_in_batches_waits_for_whole_batch(size, expected):
    web = FakeWeb(DELAYS)
    asyncio.run(fetch_in_batches(URLS, web.fetch, size))
    result = web.ended_before_each_start()
    assert result == expected, (
        f"fetch_in_batches({URLS!r}, fetch, {size}) — ile pobrań skończyło się przed startem kolejnych "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_fetch_in_batches_empty_list():
    result = asyncio.run(fetch_in_batches([], FakeWeb().fetch, 2))
    assert result == [], f"fetch_in_batches([], fetch, 2) powinno zwrócić [], a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("size", "error"),
    [(0, ValueError), (-1, ValueError), ("2", TypeError), (2.0, TypeError), (None, TypeError)],
)
def test_fetch_in_batches_rejects_bad_size(size, error):
    with pytest.raises(error):
        asyncio.run(fetch_in_batches(URLS, FakeWeb().fetch, size))


@pytest.mark.parametrize("urls", [None, "a.pl"])
def test_fetch_in_batches_rejects_non_list(urls):
    with pytest.raises(TypeError):
        asyncio.run(fetch_in_batches(urls, FakeWeb().fetch, 2))


def test_fetch_in_batches_stops_after_failed_batch():
    urls = ["a.pl", "b.pl", "c.pl", "d.pl"]
    web = FakeWeb(broken={"a.pl"})
    with pytest.raises(ConnectionError):
        asyncio.run(fetch_in_batches(urls, web.fetch, 2))
    result = web.started()
    expected = ["a.pl", "b.pl"]  # druga partia nie może już ruszyć
    assert result == expected, (
        f"fetch_in_batches({urls!r}, fetch, 2) przy niedziałającym a.pl — wystartowane pobrania "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )
