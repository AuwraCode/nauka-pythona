## Podpowiedź 1

`paginate`: licznik stron od 1 i pętla `while True:`. W każdym obrocie pobierz stronę
(`page = await fetch_page(number)`), sprawdź `isinstance(page, list)`, a na pustej stronie zakończ
generator gołym `return`. W przeciwnym razie oddaj elementy pętlą `for item in page: yield item`
i zwiększ licznik. Pusta strona to `not page` — ale sprawdzaj stronę, a nie pojedyncze elementy.

## Podpowiedź 2

`take`: po walidacji obsłuż `n == 0` (od razu `return []`). Potem `async for item in source:` —
dopisz element do listy i **zaraz potem** sprawdź, czy masz już `n` elementów; jeśli tak — `break`.
Sprawdzenie na początku pętli pobrałoby o jeden element za dużo.

## Podpowiedź 3

`batched`: zbieraj elementy w liście `batch`. Gdy `len(batch) == size`, zrób `yield batch` i zacznij
nową listę przez `batch = []` — nie przez `batch.clear()`, bo konsument trzyma już poprzednią listę
i `clear()` opróżniłoby także ją. Po pętli oddaj resztę, jeśli nie jest pusta.
