## Podpowiedź 1

Sprawdzanie każdej pary dni (kupno, sprzedaż) to dwie zagnieżdżone pętle — za wolno. Zadaj
inne pytanie: gdyby sprzedać dzisiaj, którego dnia najlepiej było kupić? W najtańszym z dni,
które już minęły.

## Podpowiedź 2

Przejdź po cenach jeden raz i trzymaj dwie zmienne: najniższą cenę widzianą do tej pory
i najlepszy zysk do tej pory (zacznij od `0` — to „nic nie kupuję”). Dla każdej ceny najpierw
sprawdź zysk ze sprzedaży dzisiaj, a dopiero potem zaktualizuj najniższą cenę — kupno musi
być przed sprzedażą.

## Podpowiedź 3

```python
if len(prices) < 2:
    return 0
cheapest = prices[0]
best = 0
for price in prices:
    best = max(best, ...)   # zysk ze sprzedaży dzisiaj
    cheapest = ...
return best
```
