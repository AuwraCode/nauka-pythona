import asyncio

import pytest

from solution import fetch_limited, fetch_per_host

GUARD = 0.5  # s — każdy scenariusz trwa najwyżej ok. 0.1 s; dłużej czeka tylko kod, który się zawiesił

CDN = [f"cdn.pl/{number}.jpg" for number in range(1, 7)]
# Różne czasy odpowiedzi — pobrania kończą się w innej kolejności, niż startują.
CDN_DELAYS = {"cdn.pl/1.jpg": 0.02, "cdn.pl/2.jpg": 0.005, "cdn.pl/4.jpg": 0.01, "cdn.pl/6.jpg": 0.015}
HOSTS = ["a.pl/1", "a.pl/2", "a.pl/3", "a.pl/4", "b.pl/1", "b.pl/2", "c.pl/1"]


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
            "(np. miejsce w semaforze nie zostało zwolnione po błędzie)."
        )


class FakeApi:
    """Udawane API miniatur: fetch(url) chwilę czeka i zwraca "miniatura <url>".

    Liczy, ile pobrań trwa naraz: łącznie (`peak`) i na każdym hoście (`host_peaks`).
    Adresy z `broken` zgłaszają ConnectionError. W `events` zapisuje ("start", url) i ("end", url).
    """

    def __init__(self, delays=None, broken=()):
        self.delays = delays or {}
        self.broken = set(broken)
        self.running = 0
        self.peak = 0
        self.host_running = {}
        self.host_peaks = {}
        self.events = []

    async def fetch(self, url):
        host = url.split("/")[0]
        self.running += 1
        self.peak = max(self.peak, self.running)
        self.host_running[host] = self.host_running.get(host, 0) + 1
        self.host_peaks[host] = max(self.host_peaks.get(host, 0), self.host_running[host])
        self.events.append(("start", url))
        try:
            await asyncio.sleep(self.delays.get(url, 0.005))
            if url in self.broken:
                raise ConnectionError(f"{url}: brak połączenia")
            return f"miniatura {url}"
        finally:
            self.running -= 1
            self.host_running[host] -= 1
            self.events.append(("end", url))

    def ended_before_start_of(self, url):
        """Ile pobrań skończyło się, zanim wystartowało pobranie url (None — nie wystartowało)."""
        ended = 0
        for kind, event_url in self.events:
            if kind == "end":
                ended += 1
            elif event_url == url:
                return ended
        return None


# --- fetch_limited ---


@pytest.mark.parametrize("limit", [1, 2, 3, 10])
def test_fetch_limited_returns_results_in_order(limit):
    api = FakeApi(CDN_DELAYS)
    result = run(fetch_limited(CDN, api.fetch, limit))
    expected = [f"miniatura {url}" for url in CDN]
    assert result == expected, f"fetch_limited({CDN!r}, fetch, {limit}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(("limit", "expected"), [(1, 1), (2, 2), (3, 3), (10, 6)])
def test_fetch_limited_respects_limit(limit, expected):
    api = FakeApi(CDN_DELAYS)
    run(fetch_limited(CDN, api.fetch, limit))
    result = api.peak  # 6 adresów: więcej niż 6 naraz się nie da
    assert result == expected, (
        f"fetch_limited({CDN!r}, fetch, {limit}) — najwięcej pobrań naraz powinno zwrócić {expected!r}, "
        f"a zwróciło {result!r}"
    )


def test_fetch_limited_starts_next_as_soon_as_slot_frees():
    urls = ["cdn.pl/wolny.jpg", "cdn.pl/a.jpg", "cdn.pl/b.jpg", "cdn.pl/c.jpg"]
    api = FakeApi({"cdn.pl/wolny.jpg": 0.1})  # reszta po 5 ms
    run(fetch_limited(urls, api.fetch, 2))
    result = [api.ended_before_start_of(url) for url in urls]
    # Wolny trzyma jedno miejsce, a drugim szybkie przechodzą jedno po drugim.
    # Partie po 2 dałyby [0, 0, 2, 2] — c.jpg i b.jpg czekałyby na wolnego.
    expected = [0, 0, 1, 2]
    assert result == expected, (
        f"fetch_limited({urls!r}, fetch, 2) — ile pobrań skończyło się przed startem każdego adresu "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("urls", "broken", "limit", "expected"),
    [
        (["a.pl/1", "a.pl/2", "a.pl/3"], {"a.pl/2"}, 2, ["miniatura a.pl/1", None, "miniatura a.pl/3"]),
        (["a.pl/1", "a.pl/2"], {"a.pl/1", "a.pl/2"}, 2, [None, None]),
        # Limit 1 i błąd na samym początku: jeśli miejsce nie wróci do semafora, reszta nigdy nie ruszy.
        (["a.pl/1", "a.pl/2", "a.pl/3"], {"a.pl/1"}, 1, [None, "miniatura a.pl/2", "miniatura a.pl/3"]),
    ],
)
def test_fetch_limited_replaces_errors_with_none(urls, broken, limit, expected):
    api = FakeApi(broken=broken)
    result = run(fetch_limited(urls, api.fetch, limit))
    assert result == expected, (
        f"fetch_limited({urls!r}, fetch, {limit}) przy niedziałających {sorted(broken)!r} "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_fetch_limited_empty_list():
    result = run(fetch_limited([], FakeApi().fetch, 2))
    assert result == [], f"fetch_limited([], fetch, 2) powinno zwrócić [], a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("urls", "limit", "error"),
    [
        (None, 2, TypeError),
        ("cdn.pl/1.jpg", 2, TypeError),
        (CDN, 0, ValueError),
        (CDN, -1, ValueError),
        (CDN, "2", TypeError),
        (CDN, 2.0, TypeError),
        (CDN, None, TypeError),
    ],
)
def test_fetch_limited_rejects_bad_arguments(urls, limit, error):
    with pytest.raises(error):
        run(fetch_limited(urls, FakeApi().fetch, limit))


# --- fetch_per_host ---


@pytest.mark.parametrize(("per_host", "total"), [(1, 10), (2, 3), (2, 10), (5, 1)])
def test_fetch_per_host_returns_results_in_order(per_host, total):
    api = FakeApi()
    result = run(fetch_per_host(HOSTS, api.fetch, per_host, total))
    expected = [f"miniatura {url}" for url in HOSTS]
    assert result == expected, (
        f"fetch_per_host({HOSTS!r}, fetch, {per_host}, {total}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("per_host", "expected_hosts", "expected_peak"),
    [
        (2, {"a.pl": 2, "b.pl": 2, "c.pl": 1}, 5),  # hosty pracują równolegle: 2 + 2 + 1
        (1, {"a.pl": 1, "b.pl": 1, "c.pl": 1}, 3),
        (3, {"a.pl": 3, "b.pl": 2, "c.pl": 1}, 6),
    ],
)
def test_fetch_per_host_limits_each_host(per_host, expected_hosts, expected_peak):
    api = FakeApi()
    run(fetch_per_host(HOSTS, api.fetch, per_host, 10))  # total=10 niczego tu nie ogranicza
    result = api.host_peaks
    assert result == expected_hosts, (
        f"fetch_per_host({HOSTS!r}, fetch, {per_host}, 10) — najwięcej pobrań naraz na każdym hoście "
        f"powinno zwrócić {expected_hosts!r}, a zwróciło {result!r}"
    )
    peak = api.peak
    assert peak == expected_peak, (
        f"fetch_per_host({HOSTS!r}, fetch, {per_host}, 10) — najwięcej pobrań naraz łącznie "
        f"powinno zwrócić {expected_peak!r}, a zwróciło {peak!r}"
    )


@pytest.mark.parametrize(("per_host", "total"), [(2, 3), (2, 1), (5, 4)])
def test_fetch_per_host_respects_total(per_host, total):
    api = FakeApi()
    run(fetch_per_host(HOSTS, api.fetch, per_host, total))
    result = (api.peak, max(api.host_peaks.values()))
    expected = (total, min(per_host, total))  # łącznie total naraz, na hoście nie więcej niż per_host
    assert result == expected, (
        f"fetch_per_host({HOSTS!r}, fetch, {per_host}, {total}) — (najwięcej naraz łącznie, najwięcej naraz "
        f"na jednym hoście) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_fetch_per_host_takes_host_slot_before_total_slot():
    urls = ["a.pl/1", "a.pl/2", "b.pl/1"]
    api = FakeApi({"a.pl/1": 0.02})
    run(fetch_per_host(urls, api.fetch, 1, 2))
    result = api.ended_before_start_of("b.pl/1")
    # a.pl/2 czeka na wolny host a.pl — nie może przy tym trzymać miejsca ogólnego,
    # więc b.pl/1 rusza od razu, obok a.pl/1.
    assert result == 0, (
        f"fetch_per_host({urls!r}, fetch, 1, 2) — ile pobrań skończyło się przed startem b.pl/1 "
        f"powinno zwrócić 0, a zwróciło {result!r}"
    )


def test_fetch_per_host_replaces_errors_with_none():
    urls = ["a.pl/1", "a.pl/2", "b.pl/1"]
    api = FakeApi(broken={"a.pl/1"})
    result = run(fetch_per_host(urls, api.fetch, 1, 2))
    expected = [None, "miniatura a.pl/2", "miniatura b.pl/1"]
    assert result == expected, (
        f"fetch_per_host({urls!r}, fetch, 1, 2) przy niedziałającym a.pl/1 powinno zwrócić {expected!r}, "
        f"a zwróciło {result!r}"
    )


def test_fetch_per_host_empty_list():
    result = run(fetch_per_host([], FakeApi().fetch, 1, 2))
    assert result == [], f"fetch_per_host([], fetch, 1, 2) powinno zwrócić [], a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("urls", "per_host", "total", "error"),
    [
        (None, 1, 2, TypeError),
        (HOSTS, 0, 2, ValueError),
        (HOSTS, 1, 0, ValueError),
        (HOSTS, "1", 2, TypeError),
        (HOSTS, 1, None, TypeError),
        (HOSTS, 1.0, 2, TypeError),
    ],
)
def test_fetch_per_host_rejects_bad_arguments(urls, per_host, total, error):
    with pytest.raises(error):
        run(fetch_per_host(urls, FakeApi().fetch, per_host, total))
