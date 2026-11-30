## Podpowiedź 1

Najpierw zamień tekst na listę słów, a dopiero potem licz. Najprościej zamienić każdy znak,
który nie jest literą, na spację: `"".join(c if c.isalpha() else " " for c in text.lower())`,
a potem podzielić wynik przez `.split()` (bez argumentu dzieli po dowolnej liczbie białych znaków).

## Podpowiedź 2

Zliczanie załatwi `collections.Counter(words)` — to słownik `{słowo: liczba}`, więc `count_words`
może zwrócić `dict(Counter(words))`. Sprawdź typy przez `isinstance` na samym początku funkcji.

## Podpowiedź 3

`Counter.most_common` przy remisie zostawia kolejność pierwszego wystąpienia, a tu remisy mają być
alfabetyczne. Posortuj pary samodzielnie kluczem z krotką: `sorted(counts.items(),
key=lambda item: (-item[1], item[0]))` — minus odwraca kolejność liczb, a słowa zostają rosnąco.
Potem weź wycinek `[:k]`.
