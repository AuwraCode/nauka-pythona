# Kompresja RLE

Run-length encoding (RLE) to prosta kompresja: serię powtórzeń tego samego znaku zapisujesz
jako ten znak i liczbę powtórzeń. `"aaabccdddd"` → `"a3b1c2d4"`.

## Zadanie

1. **`rle_encode(text)`** — koduje napis: każdą serię **sąsiadujących**, identycznych znaków zamienia
   na znak i długość serii.
   - `"aaabccdddd"` → `"a3b1c2d4"`, `"abc"` → `"a1b1c1"`, `""` → `""`
   - seria może być dłuższa niż 9: `"z" * 12` → `"z12"`
   - wielkość liter ma znaczenie: `"AAa"` → `"A2a1"`
   - spacje i polskie znaki to zwykłe znaki: `"ąą  "` (dwa razy „ą” i dwie spacje) → `"ą2 2"`
   - tekstu z cyframi nie dałoby się jednoznacznie odkodować, więc tekst zawierający cyfrę → `ValueError`
2. **`rle_decode(encoded)`** — operacja odwrotna: `"a3b1c2d4"` → `"aaabccdddd"`, `"z12"` → `"z" * 12`, `""` → `""`.
   Niepoprawny format → `ValueError`, na przykład:
   - `"3a"` — zaczyna się od cyfry,
   - `"ab2"` — po `a` brakuje liczby,
   - `"a"` — brak liczby na końcu,
   - `"a0"` — seria o długości zero.

Dla argumentu, który nie jest napisem, obie funkcje zgłaszają `TypeError`.
Dla każdego tekstu bez cyfr musi zachodzić `rle_decode(rle_encode(text)) == text`.
