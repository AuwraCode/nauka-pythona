# Najkrótsze okno

Z długiego napisu na transparencie trzeba wyciąć jeden ciągły fragment, z którego da się ułożyć
napis `letters`: fragment musi zawierać każdy znak z `letters` co najmniej tyle razy, ile razy ten
znak występuje w `letters` (kolejność nie ma znaczenia, a nadmiarowe znaki nie przeszkadzają).
Napisz funkcję `min_window(text, letters)`, która zwraca najkrótszy taki fragment napisu `text`.

Liczy się każdy znak, także spacja, a wielkość liter ma znaczenie: `"K"` i `"k"` to różne znaki.
Gdy kilka fragmentów ma tę samą najmniejszą długość, zwróć ten, który zaczyna się najwcześniej.
Gdy takiego fragmentu nie ma, zwróć pusty napis `""` — tak samo dla pustego `letters`.

## Przykłady

```python
min_window("abrakadabra", "rd")    # → 'dabr'
min_window("abrakadabra", "aaa")   # → 'akada'  (trzy litery a)
min_window("kajak", "ka")          # → 'ka'  (remis z późniejszym 'ak')
min_window("ala ma kota", "a k")   # → 'a k'  (spacja też się liczy)
min_window("banan", "nnn")         # → ''  (są tylko dwie litery n)
min_window("abrakadabra", "")      # → ''
```

## Ograniczenia

- `0 ≤ len(text) ≤ 10⁵`, `0 ≤ len(letters) ≤ 10⁵`; napisy mogą zawierać dowolne znaki. Dane są
  zawsze poprawne, nie trzeba ich sprawdzać.
- Rozwiązanie ma działać w czasie O(n + m), gdzie n = `len(text)`, a m = `len(letters)`.
  Sprawdzanie wszystkich fragmentów po kolei to co najmniej O(n²) — dla 10⁵ znaków za wolno.
