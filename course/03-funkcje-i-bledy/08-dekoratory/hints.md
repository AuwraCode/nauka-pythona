## Podpowiedź 1

Każdy dekorator ma ten sam szkielet: sprawdź `callable(func)`, zdefiniuj w środku
`wrapper(*args, **kwargs)` z dekoratorem `@functools.wraps(func)` nad nim, wywołaj w nim
`func(*args, **kwargs)` i **zwróć jego wynik**, a na końcu zwróć sam `wrapper` (bez nawiasów).
Atrybut dopiszesz jak zwykłą zmienną: `wrapper.calls = 0` jeszcze przed `return wrapper`.

## Podpowiedź 2

W `count_calls` zwiększ `wrapper.calls` **przed** wywołaniem `func` — wtedy policzy się także
wywołanie zakończone wyjątkiem. W `timed` zapisz `start = time.perf_counter()`, a wywołanie
`func` umieść w `try`; różnicę `time.perf_counter() - start` przypisz do `wrapper.last_duration`
w bloku `finally`, żeby zapisała się także po wyjątku.

## Podpowiedź 3

`retry` ma trzy poziomy: `retry(times, exceptions)` sprawdza argumenty i zwraca `decorator`,
`decorator(func)` zwraca `wrapper`, a `wrapper` w pętli `for attempt in range(1, times + 1)`
próbuje `return func(*args, **kwargs)`. W `except exceptions:` (działa i dla krotki, i dla jednej
klasy) przy ostatniej próbie użyj samego `raise`, a w pozostałych pozwól pętli przejść dalej.
