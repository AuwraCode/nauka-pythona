import asyncio

import pytest

from solution import download, first_response, with_heartbeat


async def fetch_part(part):
    """Udawane pobieranie części pliku: 1 ms czekania, wynik wielkimi literami."""
    await asyncio.sleep(0.001)
    return part.upper()


async def fetch_part_stuck_on_c(part):
    """Jak fetch_part, ale na części "c" serwer się „zawiesza” — test anuluje pobieranie wcześniej."""
    if part == "c":
        await asyncio.sleep(1)
    return await fetch_part(part)


async def cancel_download_midway(parts, saved):
    """Uruchamia download w tle, czeka, aż utknie na "c", i anuluje zadanie.

    Zwraca (saved tuż przed anulowaniem, task.cancelled() po anulowaniu).
    """
    task = asyncio.create_task(download(parts, fetch_part_stuck_on_c, saved))
    await asyncio.sleep(0.05)  # "a" i "b" pobierają się po 1 ms — po 50 ms download czeka na "c"
    before_cancel = list(saved)
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass
    return before_cancel, task.cancelled()


@pytest.mark.parametrize(
    ("parts", "expected_saved"),
    [
        (["a", "b", "c"], ["A", "B", "C"]),
        (["x"], ["X"]),
        ([], []),  # nic do pobrania
    ],
)
def test_download_saves_all_parts(parts, expected_saved):
    saved = []
    result = asyncio.run(download(parts, fetch_part, saved))
    expected = len(parts)
    assert result == expected, (
        f"download({parts!r}, fetch_part, saved) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )
    assert saved == expected_saved, (
        f"download({parts!r}, fetch_part, saved) — zawartość saved powinno zwrócić {expected_saved!r}, "
        f"a zwróciło {saved!r}"
    )


def test_download_saves_progress_part_by_part():
    parts = ["a", "b", "c", "d"]
    saved = []
    before_cancel, _ = asyncio.run(cancel_download_midway(parts, saved))
    expected = ["A", "B"]
    assert before_cancel == expected, (
        f"download({parts!r}, ...) w trakcie pobierania — zawartość saved powinno zwrócić {expected!r}, "
        f"a zwróciło {before_cancel!r}"
    )


def test_download_cancel_propagates_cancelled_error():
    saved = []
    _, cancelled = asyncio.run(cancel_download_midway(["a", "b", "c", "d"], saved))
    # Połknięte CancelledError (except bez raise) sprawia, że zadanie kończy się „normalnie”.
    assert cancelled is True, (
        f"download(...) anulowane w trakcie — task.cancelled() powinno zwrócić True, a zwróciło {cancelled!r}"
    )


def test_download_cancel_clears_saved():
    saved = []
    before_cancel, _ = asyncio.run(cancel_download_midway(["a", "b", "c", "d"], saved))
    result = (before_cancel, saved)
    expected = (["A", "B"], [])  # w trakcie były już dwie części, po anulowaniu nie ma żadnej
    assert result == expected, (
        f"download(...) anulowane w trakcie — zawartość saved (przed anulowaniem, po anulowaniu) "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("parts", [None, "abc"])
def test_download_rejects_non_list(parts):
    with pytest.raises(TypeError):
        asyncio.run(download(parts, fetch_part, []))


async def heartbeat_scenario(interval, fail=False):
    """Uruchamia with_heartbeat z pracą, która kończy się zaraz po 3. sygnale życia.

    Zwraca (wynik albo nazwa wyjątku, liczba sygnałów na koniec, liczba sygnałów chwilę później).
    """
    beats = []
    enough = asyncio.Event()

    async def beat():
        beats.append(len(beats) + 1)
        if len(beats) == 3:
            enough.set()

    async def work():
        try:
            await asyncio.wait_for(enough.wait(), 0.5)  # czekamy na 3 sygnały najwyżej 0.5 s
        except TimeoutError:
            return "brak sygnałów"  # beat() nie był wołany w tle
        if fail:
            raise ValueError("praca się nie udała")
        return "gotowe"

    try:
        outcome = await with_heartbeat(work, beat, interval)
    except ValueError:
        outcome = "ValueError"
    at_end = len(beats)
    await asyncio.sleep(5 * interval)  # gdyby sygnały szły dalej, przybyłoby ich kilka
    return outcome, at_end, len(beats)


@pytest.mark.parametrize("interval", [0.01, 0.005])
def test_with_heartbeat_returns_work_result(interval):
    result, _, _ = asyncio.run(heartbeat_scenario(interval))
    expected = "gotowe"  # "brak sygnałów" znaczy, że beat() nie był wołany w tle
    assert result == expected, (
        f"with_heartbeat(work, beat, {interval}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("interval", [0.01, 0.005])
def test_with_heartbeat_stops_beating_after_work(interval):
    _, at_end, later = asyncio.run(heartbeat_scenario(interval))
    result = (at_end, later)
    expected = (3, 3)  # 3 sygnały w trakcie pracy i ani jednego po jej końcu
    assert result == expected, (
        f"with_heartbeat(work, beat, {interval}) — liczba sygnałów (na koniec pracy, chwilę później) "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_with_heartbeat_propagates_work_error():
    async def work():
        await asyncio.sleep(0.01)
        raise ValueError("praca się nie udała")

    async def beat():
        pass

    with pytest.raises(ValueError):
        asyncio.run(with_heartbeat(work, beat, 0.005))


def test_with_heartbeat_stops_beating_after_error():
    _, at_end, later = asyncio.run(heartbeat_scenario(0.01, fail=True))
    result = (at_end, later)
    expected = (3, 3)
    assert result == expected, (
        f"with_heartbeat(work, beat, 0.01) przy błędzie w work() — liczba sygnałów (na koniec pracy, "
        f"chwilę później) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(("interval", "error"), [(0, ValueError), (-0.5, ValueError), ("0.1", TypeError), (None, TypeError)])
def test_with_heartbeat_rejects_bad_interval(interval, error):
    async def work():
        return "gotowe"

    async def beat():
        pass

    with pytest.raises(error):
        asyncio.run(with_heartbeat(work, beat, interval))


class FakeMirrors:
    """Udawane serwery lustrzane: każdy odpowiada po swoim czasie (w sekundach).

    Zapisuje, które pobrania się skończyły (`finished`), a które anulowano (`cancelled`).
    """

    def __init__(self, delays, broken=()):
        self.delays = delays
        self.broken = set(broken)
        self.finished = []
        self.cancelled = []

    async def fetch(self, url):
        try:
            await asyncio.sleep(self.delays[url])
        except asyncio.CancelledError:
            self.cancelled.append(url)
            raise
        self.finished.append(url)
        if url in self.broken:
            raise ConnectionError(f"{url}: brak połączenia")
        return f"plik z {url}"


async def race(urls, mirrors):
    """Wywołuje first_response i po chwili robi „zdjęcie” stanu serwerów.

    Zwraca (wynik albo nazwa wyjątku, anulowane, zakończone). Zdjęcie robimy jeszcze w trakcie
    asyncio.run, bo na koniec asyncio.run samo anuluje wszystko, co zostało.
    """
    try:
        outcome = await first_response(urls, mirrors.fetch)
    except ConnectionError:
        outcome = "ConnectionError"
    await asyncio.sleep(0.02)  # chwila na dokończenie anulowania
    return outcome, sorted(mirrors.cancelled), list(mirrors.finished)


RACES = [
    ({"pl.mirror": 0.05, "de.mirror": 0.005, "us.mirror": 0.1}, "de.mirror"),  # zwycięzca w środku
    ({"pl.mirror": 0.005, "de.mirror": 0.05}, "pl.mirror"),  # zwycięzca pierwszy na liście
    ({"pl.mirror": 0.1, "de.mirror": 0.05, "us.mirror": 0.005}, "us.mirror"),  # zwycięzca ostatni
    ({"pl.mirror": 0.005}, "pl.mirror"),  # tylko jeden serwer
]


@pytest.mark.parametrize(("delays", "winner"), RACES)
def test_first_response_returns_fastest(delays, winner):
    urls = list(delays)
    result, _, _ = asyncio.run(race(urls, FakeMirrors(delays)))
    expected = (winner, f"plik z {winner}")
    assert result == expected, f"first_response({urls!r}, fetch) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(("delays", "winner"), [race for race in RACES if len(race[0]) > 1])
def test_first_response_cancels_the_rest(delays, winner):
    urls = list(delays)
    _, result, _ = asyncio.run(race(urls, FakeMirrors(delays)))
    expected = sorted(url for url in urls if url != winner)
    assert result == expected, (
        f"first_response({urls!r}, fetch) — anulowane pobrania powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_first_response_does_not_wait_for_slower_mirrors():
    delays = {"pl.mirror": 0.05, "de.mirror": 0.005, "us.mirror": 0.1}
    urls = list(delays)
    _, _, result = asyncio.run(race(urls, FakeMirrors(delays)))
    expected = ["de.mirror"]
    assert result == expected, (
        f"first_response({urls!r}, fetch) — zakończone pobrania powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_first_response_propagates_error_of_first_finished():
    delays = {"pl.mirror": 0.05, "de.mirror": 0.005}
    with pytest.raises(ConnectionError):
        asyncio.run(first_response(list(delays), FakeMirrors(delays, broken={"de.mirror"}).fetch))


def test_first_response_cancels_the_rest_after_error():
    delays = {"pl.mirror": 0.05, "de.mirror": 0.005}
    urls = list(delays)
    result = asyncio.run(race(urls, FakeMirrors(delays, broken={"de.mirror"})))[:2]
    expected = ("ConnectionError", ["pl.mirror"])
    assert result == expected, (
        f"first_response({urls!r}, fetch) przy błędzie de.mirror — (wyjątek, anulowane) "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_first_response_rejects_empty_list():
    with pytest.raises(ValueError):
        asyncio.run(first_response([], FakeMirrors({}).fetch))


@pytest.mark.parametrize("urls", [None, "pl.mirror"])
def test_first_response_rejects_non_list(urls):
    with pytest.raises(TypeError):
        asyncio.run(first_response(urls, FakeMirrors({}).fetch))
