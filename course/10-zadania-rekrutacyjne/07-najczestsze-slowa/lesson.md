# Najczęstsze słowa

Zliczanie słów to podstawa analizy tekstu: chmury tagów, wyszukiwarki, statystyki opinii klientów.
Policz słowa w tekście i wybierz `k` najczęstszych.

## Zadanie

**Słowo** to najdłuższy ciąg kolejnych liter, a litera to znak, dla którego `str.isalpha()` zwraca
`True` (także polskie litery). Wszystkie inne znaki — spacje, interpunkcja, cyfry, podkreślnik —
tylko rozdzielają słowa. Wielkość liter nie ma znaczenia: „Kot”, „kot” i „KOT” to jedno słowo,
które w wynikach zapisujesz małymi literami.

1. **`count_words(text)`** — słownik `{słowo: liczba wystąpień}`:
   - `count_words("Kot, kot i KOT!")` → `{"kot": 3, "i": 1}`
   - `count_words("R2D2")` → `{"r": 1, "d": 1}` — cyfry rozdzielają słowa
   - `count_words("")` → `{}`
2. **`top_words(text, k)`** — lista `k` najczęstszych słów jako krotki `(słowo, liczba)`,
   od najczęstszego. Słowa o tej samej liczbie wystąpień ustaw rosnąco (zwykłe porównanie
   napisów: `"a" < "b"`).
   - `top_words("kot pies kot ryba pies kot", 2)` → `[("kot", 3), ("pies", 2)]`
   - `top_words("b a c b a", 2)` → `[("a", 2), ("b", 2)]` — remis, więc „a” przed „b”
   - gdy różnych słów jest mniej niż `k`, zwróć wszystkie; `k == 0` → `[]`
   - ujemne `k` → `ValueError`

`TypeError` zgłoś, gdy `text` nie jest napisem albo `k` nie jest liczbą całkowitą.
