## Podpowiedź 1

Semafor utwórz wewnątrz korutyny, raz, zanim uruchomisz pobrania: `semaphore = asyncio.Semaphore(limit)`.
Potem napisz wewnętrzną korutynę dla jednego adresu — `async with semaphore:`, a w środku pobranie —
i uruchom ją dla wszystkich adresów przez `asyncio.gather` z gwiazdką. `gather` dba o kolejność wyników.

## Podpowiedź 2

Zamianę wyjątku na `None` zrób w osobnej małej korutynie: `try: return await fetch(url)` i
`except Exception: return None`. Przyda się w obu zadaniach. Nie musisz niczego zwalniać ręcznie —
`async with` odda miejsce w semaforze także wtedy, gdy w środku poleci wyjątek.

## Podpowiedź 3

W `fetch_per_host` przygotuj przed startem słownik `{host: asyncio.Semaphore(per_host)}` dla wszystkich
hostów z `urls` (host to `url.split("/")[0]`) i jeden `asyncio.Semaphore(total)`. W korutynie dla
jednego adresu zagnieźdź bloki: zewnętrzny `async with` na semaforze hosta, wewnętrzny — na ogólnym.
