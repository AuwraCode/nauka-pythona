# Słowa w odwrotnej kolejności

Wiadomość dotarła poprzestawiana: każde słowo jest zapisane poprawnie, ale kolejność słów
jest odwrócona. Napisz funkcję `reverse_words(text)`, która zwraca słowa z napisu `text`
w odwrotnej kolejności — ostatnie słowo ma trafić na początek, a pierwsze na koniec.
Słowo to ciąg znaków bez spacji, więc litery w słowach się nie zmieniają, a przecinki
i kropki zostają przy swoich słowach.

W wyniku słowa rozdziela dokładnie jedna spacja i nie ma spacji na początku ani na końcu,
nawet jeśli w `text` było ich więcej: `"  raz   dwa "` daje `"dwa raz"`. Pusty napis
i napis złożony z samych spacji dają pusty napis `""`.

## Przykłady

```python
reverse_words("pociąg rusza o ósmej")       # → "ósmej o rusza pociąg"
reverse_words("  nie   ma    pośpiechu  ")  # → "pośpiechu ma nie"
reverse_words("Tak, jasne.")                # → "jasne. Tak,"
reverse_words("samotnie")                   # → "samotnie"
reverse_words("     ")                      # → ""
```

## Ograniczenia

- `0 ≤ len(text) ≤ 10 000`; `text` składa się z liter, cyfr, znaków interpunkcyjnych
  i spacji (bez tabulatorów i znaków nowej linii).
- Rozwiązanie ma działać w czasie O(n), gdzie n to długość `text`.
