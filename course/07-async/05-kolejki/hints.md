## Podpowiedź 1

`produce`: najpierw walidacja (przyda się też w `process_all`, więc możesz wydzielić ją do funkcji
pomocniczej). Potem `for index, item in enumerate(items):` z `await queue.put((index, item))`
i druga pętla, która wkłada `None` tyle razy, ile jest konsumentów.

## Podpowiedź 2

`consume`: `while True:` i `entry = await queue.get()`. Jeśli `entry is None` — `queue.task_done()`
i `return` z licznikiem. W przeciwnym razie rozpakuj `index, item = entry`, zapisz
`await handle(item)` pod `results[index]`, wywołaj `queue.task_done()` i zwiększ licznik.

## Podpowiedź 3

`process_all`: `queue = asyncio.Queue()`, `results = [None] * len(items)`, a potem jedno
`await asyncio.gather(...)`: pierwszy argument to `produce(queue, items, workers)`, a dalej
`*(consume(queue, handle, results) for _ in range(workers))`. Wszyscy konsumenci piszą do tej samej
listy `results`, każdy pod swój indeks — kolejność wyników zgadza się sama.
