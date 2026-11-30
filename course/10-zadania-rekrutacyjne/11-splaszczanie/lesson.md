# Spłaszczanie struktur

Dane z API albo z pliku JSON bywają głęboko zagnieżdżone, a raport, arkusz czy tabela w bazie
potrzebują ich w płaskiej postaci: listy bez podlist albo słownika z kluczami w rodzaju
`"adres.miasto"`.

## Zadanie

Żadna z funkcji nie zmienia danych, które dostaje — obie zwracają nowe obiekty.

1. **`flatten_list(items)`** — zwraca płaską listę wszystkich elementów z dowolnie głęboko
   zagnieżdżonych list, w kolejności od lewej do prawej:
   - `flatten_list([1, [2, [3, [4]], 5]])` → `[1, 2, 3, 4, 5]`
   - rozwijasz tylko listy — krotki, napisy, słowniki i inne wartości to pojedyncze elementy:
     `flatten_list([(1, 2), "ab", [{"x": 1}]])` → `[(1, 2), "ab", {"x": 1}]`
   - puste podlisty znikają: `flatten_list([[], [[]], 1])` → `[1]`
2. **`flatten_dict(data, sep=".")`** — zwraca słownik bez zagnieżdżeń: klucze kolejnych poziomów
   łączy separator `sep`.

   ```python
   flatten_dict({"id": 7,
                 "adres": {"miasto": "Kraków",
                           "geo": {"lat": 50.06, "lon": 19.94}}})
   # {"id": 7, "adres.miasto": "Kraków", "adres.geo.lat": 50.06,
   #  "adres.geo.lon": 19.94}
   ```

   - spłaszczasz tylko słowniki — listy i inne wartości przepisujesz bez zmian:
     `flatten_dict({"tagi": ["a", "b"]})` → `{"tagi": ["a", "b"]}`
   - pusty zagnieżdżony słownik nie daje żadnego klucza: `flatten_dict({"a": {}, "b": 1})` → `{"b": 1}`
   - inny separator: `flatten_dict({"a": {"b": 1}}, sep="_")` → `{"a_b": 1}`
   - klucze słowników to napisy; gdy dwa różne klucze po spłaszczeniu dają ten sam napis,
     np. `{"a.b": 1, "a": {"b": 2}}`, zgłoś `ValueError`.

`TypeError` zgłoś, gdy `items` nie jest listą albo `data` nie jest słownikiem.
