## Podpowiedź 1

Użyj listy jako **stosu**: nawias otwierający dokładasz na koniec (`append`), a przy zamykającym
sprawdzasz ostatni otwarty (`stack[-1]`) i zdejmujesz go (`pop()`). Każdy znak odwiedzasz raz,
więc złożoność to O(n).

## Podpowiedź 2

Pasujący nawias otwierający znajdziesz po pozycji: `"([{"[")]}".index(char)]`.
Na stosie trzymaj **indeksy** nawiasów, a nie same znaki — przydadzą się w `first_error_index`,
a sam znak odczytasz jako `text[index]`.

## Podpowiedź 3

Po przejściu całego tekstu: jeśli stos nie jest pusty, najwcześniejszy niezamknięty nawias leży
na jego dnie — `stack[0]`. A `is_balanced` to po prostu `first_error_index(text) == -1`.
