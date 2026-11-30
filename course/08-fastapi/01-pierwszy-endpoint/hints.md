## Podpowiedź 1

Każdy endpoint to osobna funkcja z dekoratorem `@app.get("/ścieżka")`, zapisana w środku `create_app`,
przed `return app`. Funkcja po prostu zwraca słownik albo listę — na JSON zamieni je FastAPI.

## Podpowiedź 2

W `price_stats` zacznij od `if not items:` i zgłoś wtedy `ValueError`. Potem zbierz same ceny do listy:
`prices = [item["price"] for item in items]` — `len`, `min`, `max` i `sum` zrobią resztę.
Średnią zaokrąglij przez `round(..., 2)`.

## Podpowiedź 3

Pozycje wegańskie wybierzesz list comprehension z warunkiem `if item["vegan"]`. Nazwy posortuj przez
`sorted(item["name"] for item in MENU)` — nie przez `.sort()`, które przestawia samo `MENU` i zwraca `None`.
W `/menu/stats` wystarczy `return price_stats(MENU)`.
