# Rozwiązanie wzorcowe — zadanie „Pobieranie w tle”.
import asyncio


async def download(parts, fetch_part, saved):
    """Pobiera części po kolei i dopisuje je do saved; przy anulowaniu czyści saved."""
    if not isinstance(parts, list):
        raise TypeError(f"parts musi być listą, a jest typu {type(parts).__name__}")
    try:
        for part in parts:
            saved.append(await fetch_part(part))  # postęp widać od razu, część po części
    except asyncio.CancelledError:
        saved.clear()  # nie zostawiamy połowy pliku
        raise  # bez tego zadanie udawałoby, że skończyło się normalnie
    return len(parts)


async def with_heartbeat(work, beat, interval):
    """Wykonuje await work(), a w tle co interval sekund woła await beat(). Zwraca wynik work()."""
    if not isinstance(interval, (int, float)):
        raise TypeError(f"interval musi być liczbą, a jest typu {type(interval).__name__}")
    if interval <= 0:
        raise ValueError("interval musi być dodatni")

    async def heartbeat():
        while True:  # pętla bez końca — zatrzyma ją dopiero cancel()
            await beat()
            await asyncio.sleep(interval)

    task = asyncio.create_task(heartbeat())  # rusza przy pierwszym await poniżej
    try:
        return await work()
    finally:
        # finally wykona się i po zwykłym return, i po wyjątku z work().
        task.cancel()
        try:
            await task  # czekamy, aż zadanie naprawdę się zakończy
        except asyncio.CancelledError:
            pass  # to anulowanie sami zleciliśmy — nie jest błędem


async def first_response(urls, fetch):
    """Zwraca (url, wynik) pobrania, które skończy się pierwsze; pozostałe anuluje."""
    if not isinstance(urls, list):
        raise TypeError(f"urls musi być listą, a jest typu {type(urls).__name__}")
    if not urls:
        raise ValueError("urls nie może być pustą listą")
    # asyncio.wait zwraca zbiory zadań — słownik powie, który adres należy do którego zadania.
    tasks = {asyncio.create_task(fetch(url)): url for url in urls}
    done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
    for task in pending:
        task.cancel()
    # Dajemy anulowanym zadaniom dokończyć sprzątanie; return_exceptions połyka ich CancelledError.
    await asyncio.gather(*pending, return_exceptions=True)
    winner = next(iter(done))  # w testach w danej chwili kończy się tylko jedno zadanie
    return tasks[winner], winner.result()  # result() zgłosi wyjątek, jeśli zwycięzca go zgłosił
