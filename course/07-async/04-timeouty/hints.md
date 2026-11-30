## Podpowiedź 1

Walidację limitu napisz raz, jako małą zwykłą funkcję pomocniczą: najpierw
`isinstance(value, (int, float))`, potem `value <= 0`. Wywołuj ją na początku każdej korutyny.
W `fetch_or_default` wystarczy `try: return await asyncio.wait_for(fetch(url), timeout)`
i `except TimeoutError: return default`.

## Podpowiedź 2

W `fetch_with_retries` użyj pętli `for _ in range(attempts):` z takim samym `try` jak wyżej, ale
w `except TimeoutError:` po prostu przejdź do kolejnej próby (`continue`). Każda próba woła `fetch(url)`
od nowa — zużytej korutyny nie da się uruchomić drugi raz. Gdy pętla się skończy, żadna próba
nie zdążyła: `raise TimeoutError(...)`.

## Podpowiedź 3

W `fetch_until_deadline` całą pętlę `for` wstaw do `async with asyncio.timeout(deadline):`, a `try` /
`except TimeoutError` umieść **na zewnątrz** tego bloku. Wyniki zapisuj do słownika na bieżąco —
to, co zdążyło, zostanie. Na końcu `skipped` to adresy z `urls`, których nie ma w słowniku.
