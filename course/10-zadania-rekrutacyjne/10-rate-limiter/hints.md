## Podpowiedź 1

Dla każdego klienta trzymaj chwile jego **przyjętych** żądań, od najstarszej: słownik
`client_id -> kolejka`. Przy każdym wywołaniu najpierw wyrzuć z kolejki żądania, które wypadły
z okna — takie, dla których `now - t >= window`. To, co zostanie, to żądania w oknie `(now - window, now]`.

## Podpowiedź 2

Czas rośnie, więc przeterminowane żądania leżą zawsze na początku kolejki. `collections.deque`
zdejmuje element z początku w O(1): `while requests and now - requests[0] >= self.window:
requests.popleft()`. Potem `allow` porównuje `len(requests)` z limitem, a `remaining` zwraca
`self.limit - len(requests)`.

## Podpowiedź 3

Do pilnowania czasu zapamiętaj w atrybucie ostatnie `now` (na początku `None`) i sprawdzaj je na
początku obu metod: mniejsze `now` → `ValueError`, w przeciwnym razie zapisz nową wartość.
Odrzucone żądanie po prostu nie trafia do kolejki — `return False` przed `append`.
