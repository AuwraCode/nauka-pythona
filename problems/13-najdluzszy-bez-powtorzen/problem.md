# Najdłuższy fragment bez powtórzeń

Na sznurek nawleczono koraliki, a napis `text` opisuje ich kolory — jeden znak to jeden koralik.
Trzeba odciąć jak najdłuższy kawałek sznurka, na którym żaden kolor się nie powtarza. Napisz funkcję
`longest_unique(text)`, która zwraca najdłuższy spójny fragment napisu `text` (znaki stojące obok
siebie), w którym każdy znak występuje najwyżej raz.

Jeśli kilka fragmentów ma tę samą, największą długość, zwróć ten, który zaczyna się najwcześniej.
Każdy znak liczy się osobno — także spacja, cyfra czy polska litera, a `"A"` i `"a"` to dwa różne
znaki. Dla pustego napisu wynikiem jest pusty napis `""`.

## Przykłady

```python
longest_unique("abrakadabra")   # → 'brak'  (a nie późniejsze 'dabr')
longest_unique("kajak")         # → 'kaj'   ('jak' zaczyna się dalej)
longest_unique("Ala ma kota")   # → 'ma kot'  (spacja to też znak)
longest_unique("aaaa")          # → 'a'
longest_unique("")              # → ''
```

## Ograniczenia

- `0 ≤ len(text) ≤ 100 000`; napis może zawierać dowolne znaki.
- Oczekiwana złożoność: O(n), czyli jedno przejście po napisie. Sprawdzanie każdego fragmentu osobno
  daje dobry wynik, ale zajmuje O(n³) — przy długim napisie to wieczność.
