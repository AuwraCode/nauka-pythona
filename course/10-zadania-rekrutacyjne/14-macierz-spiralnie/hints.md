## Podpowiedź 1

Trzymaj cztery granice jeszcze nieodczytanego prostokąta: `top`, `bottom`, `left`, `right`.
Jeden obrót pętli odczytuje cały obwód (górny wiersz, prawą kolumnę, dolny wiersz, lewą kolumnę),
a potem zwęża prostokąt: `top += 1`, `bottom -= 1`, `left += 1`, `right -= 1`. Pętla trwa,
dopóki `top <= bottom and left <= right`.

## Podpowiedź 2

Uważaj na prostokąt z jednym wierszem albo jedną kolumną: dolny wiersz czytaj tylko wtedy, gdy
`top < bottom`, a lewą kolumnę — gdy `left < right`, inaczej elementy się powtórzą. Pustą macierz
i różne długości wierszy obsłuż przed pętlą, a do odczytu używaj indeksów zamiast `pop()`,
żeby nie zmieniać wejścia.

## Podpowiedź 3

`spiral_matrix` może iść „jak wąż”: zacznij w `(0, 0)` z kierunkiem w prawo `(0, 1)` i wpisuj
kolejne liczby. Gdy następna komórka wychodzi poza macierz albo jest już wypełniona, skręć w prawo:
`d_row, d_col = d_col, -d_row`. Macierz utwórz jako `[[0] * n for _ in range(n)]`
(a nie `[[0] * n] * n` — tam wszystkie wiersze byłyby tą samą listą).
