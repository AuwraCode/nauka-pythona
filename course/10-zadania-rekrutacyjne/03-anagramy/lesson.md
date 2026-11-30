# Anagramy

Anagram to słowo albo zdanie ułożone z tych samych liter co inne, tylko w innej kolejności:
„kot” i „tok”, „ryba” i „bary”, „Dormitory” i „dirty room”. Sprawdzanie i grupowanie anagramów
to częste zadanie na rozmowach rekrutacyjnych.

## Zadanie

Dwa napisy są **anagramami**, jeśli po pominięciu spacji i bez rozróżniania wielkości liter składają
się z tych samych znaków w tych samych ilościach. Pomijasz wyłącznie spacje — pozostałe znaki
(cyfry, interpunkcja, polskie litery) liczą się normalnie.

1. **`is_anagram(first, second)`** — `True`, jeśli `first` i `second` są anagramami, w przeciwnym
   razie `False`.
   - `is_anagram("kot", "tok")` → `True`, `is_anagram("Ryba", "BARY")` → `True`
   - `is_anagram("Dormitory", "dirty room")` → `True` — spacje i wielkość liter nie mają znaczenia
   - `is_anagram("kot", "kat")` → `False`, `is_anagram("kot", "koty")` → `False`
   - liczy się też liczba powtórzeń: `is_anagram("aab", "abb")` → `False`
   - napis jest anagramem samego siebie, także pusty: `is_anagram("", "")` → `True`
2. **`group_anagrams(words)`** — dzieli listę słów na grupy anagramów i zwraca listę grup
   (każda grupa to lista słów):
   - słowa w grupie są w kolejności z listy wejściowej i w oryginalnej pisowni;
   - grupy są w kolejności pierwszego wystąpienia: grupa słowa, które pojawia się na liście
     wcześniej, stoi wcześniej w wyniku;
   - powtórzone słowo trafia do swojej grupy tyle razy, ile razy wystąpiło;
   - `group_anagrams([])` → `[]`.

   ```python
   group_anagrams(["kot", "kos", "tok", "lis", "sok", "kto"])
   # [["kot", "tok", "kto"], ["kos", "sok"], ["lis"]]
   ```

`TypeError` zgłoś, gdy `first` albo `second` nie jest napisem, a także gdy `words` nie jest listą
albo któryś z jej elementów nie jest napisem.

Na rozmowie oszacuj złożoność czasową grupowania dla `n` słów o długości najwyżej `k`.
