## Podpowiedź 1

`count_words` to wzorzec zliczania z lekcji: pusty słownik przed pętlą, a w pętli
`counts[word] = counts.get(word, 0) + 1`. Zanim policzysz słowo, zamień je na małe litery
i oczyść przez `strip(".,!?;:")`; jeśli zostanie pusty napis, przejdź do następnego (`continue`).

## Podpowiedź 2

W `invert` przejdź po `mapping.items()` i wpisuj pary odwrotnie: `result[value] = key`. Zanim
wpiszesz, sprawdź `if value in result:` — jeśli wartość już jest kluczem wyniku, to się powtarza,
więc zgłoś `ValueError`.

## Podpowiedź 3

W `update_stock` zacznij od `result = stock.copy()` i nanoś zmiany tylko na `result` — wtedy nawet
błąd w połowie pętli nie zepsuje `stock`. Dla każdej pary z `changes.items()` policz
`result.get(product, 0) + change`. Wynik poniżej zera to `ValueError`, wynik `0` to usunięcie przez
`result.pop(product, None)` (bez błędu, gdy klucza nie ma), a każdy inny wynik wpisz do `result`.
