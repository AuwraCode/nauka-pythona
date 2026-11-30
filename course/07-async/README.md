# 07 — Programowanie asynchroniczne

`async` i `await`: jak czekać na wiele operacji wejścia-wyjścia naraz.
Testy w tym module wywołują kod przez `asyncio.run()` — bez wtyczki pytest-asyncio.

Sieci nie ma: czekanie na serwer udaje `asyncio.sleep`, a testy przekazują do zadań udawane
korutyny (`fetch`, `get_rate`, `handle`…) i zapisują, co i kiedy się wydarzyło — dzięki temu
sprawdzają kolejność zdarzeń i liczbę zadań działających naraz zamiast mierzyć czas.

## Lekcje

1. `01-async-await` — korutyny, `async def`, `await`, `asyncio.run()` (kantor)
2. `02-gather` — współbieżne zadania, `asyncio.gather()`, `return_exceptions`, pobieranie partiami
3. `03-taski` — `asyncio.create_task()`, anulowanie zadań (`CancelledError`), `asyncio.wait()`
4. `04-timeouty` — `asyncio.timeout()`, `asyncio.wait_for()`, ponawianie prób
5. `05-kolejki` — `asyncio.Queue`, wzorzec producent–konsument, strażnik, `task_done()` / `join()`
6. `06-semafory` — ograniczanie współbieżności (`asyncio.Semaphore`), osobny limit dla każdego serwera
7. `07-async-iteratory` — `async for`, asynchroniczne generatory, leniwe stronicowanie
