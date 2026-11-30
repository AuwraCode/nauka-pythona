# Odległość edycyjna

Korektor pisowni, który w miejsce literówki podpowiada poprawne słowo, musi umieć zmierzyć, jak
bardzo dwa słowa się różnią. Służy do tego odległość edycyjna: najmniejsza liczba operacji, które
zmieniają napis `first` w napis `second`. Jedna operacja to wstawienie jednego znaku, usunięcie
jednego znaku albo zamiana jednego znaku na inny — przestawienie dwóch sąsiednich liter to więc
już dwie operacje. Napisz funkcję `edit_distance(first, second)`, która zwraca tę liczbę.

Napisz też funkcję `closest_word(word, dictionary)`, która zwraca słowo z listy `dictionary`
o najmniejszej odległości edycyjnej od `word`. Gdy kilka słów jest równie blisko, zwróć to, które
jest pierwsze alfabetycznie (najmniejsze przy porównaniu napisów `<`). Dla pustej listy zwróć
`None`.

## Przykłady

```python
edit_distance("kot", "kos")        # → 1  (zamiana t na s)
edit_distance("las", "lasy")       # → 1  (wstawienie y)
edit_distance("kot", "kto")        # → 2  (przestawienie liter)
edit_distance("sobota", "robot")   # → 2  (zamiana s na r, usunięcie a)
edit_distance("", "dom")           # → 3
closest_word("klawiatra", ["kalendarz", "klawiatura", "klatka"])
# → 'klawiatura'  (odległości: 6, 1, 4)
closest_word("lys", ["lis", "los", "las"])   # → 'las'  (remis po 1)
closest_word("kot", [])                      # → None
```

## Ograniczenia

- Napisy składają się wyłącznie z małych liter `a`–`z`, bez polskich znaków — nie trzeba tego
  sprawdzać. `0 ≤ len(first), len(second) ≤ 100`.
- `0 ≤ len(dictionary) ≤ 1000`; słowa w słowniku mają od 1 do 20 liter, a `word` — od 0 do 20.
- `edit_distance` ma działać w czasie O(n·m), gdzie n i m to długości napisów. Możliwych ciągów
  operacji jest wykładniczo wiele, więc wszystkich nie da się przejrzeć.
