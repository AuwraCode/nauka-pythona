# Cache LRU

Cache trzyma wyniki kosztownych operacji (zapytań do bazy, odpowiedzi z API), ale ma ograniczoną
pojemność. Strategia **LRU** (*least recently used*) przy braku miejsca usuwa element, którego
najdłużej nikt nie używał. Na tej zasadzie działa m.in. `functools.lru_cache`.

## Zadanie

Napisz klasę **`LRUCache`**:

- **`LRUCache(capacity)`** — pusty cache, który mieści najwyżej `capacity` elementów. `capacity` musi
  być liczbą całkowitą (`int`) większą od zera: inny typ → `TypeError`, `0` lub mniej → `ValueError`.
- **`put(key, value)`** — zapisuje wartość pod kluczem (istniejący klucz nadpisuje). Klucz staje się
  najświeżej użyty. Gdy po zapisie elementów jest więcej niż `capacity`, usuń najdawniej użyty.
- **`get(key, default=None)`** — zwraca wartość spod klucza i oznacza klucz jako najświeżej użyty.
  Dla brakującego klucza zwraca `default` i niczego nie zmienia. Zapisane `None` to też wartość:
  `get` zwraca wtedy `None`, a nie `default`.
- **`len(cache)`** — liczba zapisanych elementów.
- **`key in cache`** — czy klucz jest w cache. Samo sprawdzenie **nie** zmienia kolejności użycia.
- **`keys()`** — lista kluczy od najdawniej do najświeżej użytego.

Operacje `get`, `put`, `len` i `in` mają działać w czasie O(1); `keys()` może działać w O(n).
Możesz użyć `collections.OrderedDict`, ale nie `functools.lru_cache`.

```python
cache = LRUCache(2)
cache.put("a", 1)
cache.put("b", 2)
cache.get("a")     # 1 — teraz "a" jest najświeżej użyte
cache.put("c", 3)  # brak miejsca: wypada "b", najdawniej użyte
cache.get("b")     # None
cache.keys()       # ["a", "c"]
len(cache)         # 2
```

Na rozmowie podaj złożoność każdej operacji i wyjaśnij, skąd się bierze.
