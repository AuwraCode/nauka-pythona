## Podpowiedź 1

Zacznij od `insert_position` — pozostałe funkcje łatwo na niej oprzeć. Szukasz **pierwszego
indeksu, pod którym element jest `>= target`** (albo `len(items)`, gdy takiego nie ma). Trzymaj
przedział `[low, high)` z `low = 0` i `high = len(items)` i zawężaj go, dopóki `low < high`.

## Podpowiedź 2

W pętli weź `middle = (low + high) // 2`. Jeśli `items[middle] < target`, szukany indeks jest na
prawo: `low = middle + 1`. W przeciwnym razie `middle` może być odpowiedzią, więc go nie odrzucaj:
`high = middle`. Po pętli `low == high` to wynik. `binary_search` sprawdza tylko, czy pod tym
indeksem rzeczywiście leży `target`.

## Podpowiedź 3

Wszystkie wystąpienia `target` leżą obok siebie. Druga funkcja pomocnicza, która szuka pierwszego
elementu **`> target`** (zmienia się tylko warunek: `<=` zamiast `<`), daje koniec tego bloku,
więc `count_occurrences` to różnica dwóch indeksów.
