## Podpowiedź 1

Zacznij od sprawdzenia typu: `isinstance(urls, list)` (przyda się w każdej z trzech korutyn — możesz
wydzielić je do małej funkcji pomocniczej). Potem zbuduj korutyny dla wszystkich adresów i przekaż je
do `asyncio.gather` z gwiazdką. `gather` sam pilnuje kolejności wyników.

## Podpowiedź 2

W `fetch_report` dodaj do `gather` argument `return_exceptions=True`. Wyniki sparuj z adresami
przez `for url, outcome in zip(urls, outcomes)` — każdy `outcome` to albo treść strony, albo obiekt
wyjątku, który rozpoznasz przez `isinstance(outcome, Exception)`. Na końcu `return results, failed`.

## Podpowiedź 3

W `fetch_in_batches` sprawdź `size` przed pętlą — dla ujemnego kroku `range` po cichu nic by nie zwrócił.
Potem `for start in range(0, len(urls), size)`: weź partię `urls[start:start + size]`, poczekaj
na `gather` całej partii i doklej jej wyniki do listy przez `extend`. Wyjątek z `await` sam przerwie pętlę.
