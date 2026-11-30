## Podpowiedź 1

Wycinek `text[::-1]` odwróci cały napis — razem z literami w słowach, a tu słowa mają zostać
czytelne. Zacznij od rozbicia tekstu na listę słów. Która wersja `split` od razu pozbędzie się
nadmiarowych spacji?

## Podpowiedź 2

`text.split()` bez argumentu zwraca same słowa, bez pustych kawałków. Przejdź po tej liście
od końca — `range` z krokiem `-1` — i zbieraj słowa w nowej liście. Na koniec połącz je przez
`" ".join(...)`. Z pustej listy powstanie pusty napis, więc brzegowe przypadki obsłużą się same.

## Podpowiedź 3

```python
words = text.split()
backwards = []
for i in range(..., -1, -1):   # od ostatniego indeksu do 0
    backwards.append(...)
return " ".join(backwards)
```
