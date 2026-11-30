## Podpowiedź 1

`download`: po sprawdzeniu typu owiń całą pętlę (`saved.append(await fetch_part(part))`) w `try`.
W `except asyncio.CancelledError:` wyczyść listę przez `saved.clear()` i zakończ blok gołym `raise` —
bez niego zadanie nie będzie oznaczone jako anulowane.

## Podpowiedź 2

`with_heartbeat`: wewnątrz zdefiniuj małą korutynę z pętlą `while True:` (`await beat()`, potem
`await asyncio.sleep(interval)`) i uruchom ją przez `task = asyncio.create_task(...)`.
Pracę wykonaj w `try: return await work()`, a w `finally:` wywołaj `task.cancel()` i poczekaj
na zadanie: `await task` w `try` / `except asyncio.CancelledError: pass`.

## Podpowiedź 3

`first_response`: zbuduj słownik `{asyncio.create_task(fetch(url)): url for url in urls}` —
`asyncio.wait` przyjmie go jak zbiór zadań, a słownik powie, który adres wygrał. Po
`done, pending = await asyncio.wait(...)` wywołaj `cancel()` na każdym zadaniu z `pending`, a zwycięzcę
weź z `done` (np. `next(iter(done))`): `winner.result()` zwraca wynik albo zgłasza wyjątek zadania.
