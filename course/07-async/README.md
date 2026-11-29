# 07 — Programowanie asynchroniczne

`async` i `await`: jak czekać na wiele operacji wejścia-wyjścia naraz.
Testy w tym module wywołują kod przez `asyncio.run()` — bez wtyczki pytest-asyncio.

## Planowane lekcje

1. `01-async-await` — korutyny, `async def`, `await`, `asyncio.run()`
2. `02-gather` — współbieżne zadania, `asyncio.gather()`
3. `03-taski` — `asyncio.create_task()`, anulowanie zadań
4. `04-timeouty` — `asyncio.timeout()`, `asyncio.wait_for()`
5. `05-kolejki` — `asyncio.Queue`, wzorzec producent–konsument
6. `06-semafory` — ograniczanie współbieżności (`asyncio.Semaphore`)
7. `07-async-iteratory` — `async for`, asynchroniczne generatory
