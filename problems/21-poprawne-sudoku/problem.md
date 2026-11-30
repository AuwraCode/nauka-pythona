# Poprawna plansza sudoku

Przed drukiem gazeta sprawdza, czy w sudoku nie wkradła się literówka. Plansza `board` to lista
9 napisów po 9 znaków: cyfra od `1` do `9` to wpisana liczba, a `.` — puste pole. Plansza jest
poprawna, gdy żadna cyfra nie powtarza się w żadnym wierszu, w żadnej kolumnie ani w żadnym
z dziewięciu kwadratów 3 × 3, na które dzielą planszę grube linie. Puste pola się nie liczą, a to,
czy sudoku da się rozwiązać do końca, nie ma znaczenia.

Napisz dwie funkcje:

- `is_valid_sudoku(board)` — zwraca `True`, gdy plansza jest poprawna, a w przeciwnym razie `False`.
- `conflicts(board)` — zwraca listę wszystkich pól, które biorą udział w jakimkolwiek powtórzeniu,
  jako krotki `(wiersz, kolumna)` numerowane od 0. Każde pole występuje w wyniku raz, nawet gdy
  powtarza się z kilkoma innymi polami. Lista jest posortowana rosnąco: po wierszu, a w obrębie
  wiersza po kolumnie. Dla poprawnej planszy wynikiem jest `[]`.

## Przykłady

```python
board = [
    "...4.....",
    "..8..5.7.",
    "2......38",
    "8...513..",
    "5713...8.",
    ".342..7..",
    "193.42...",
    "4.2..7..3",
    ".......4.",
]
is_valid_sudoku(board)   # → True
conflicts(board)         # → []

board[2] = "2..2...38"   # druga dwójka w wierszu 2
is_valid_sudoku(board)   # → False
conflicts(board)         # → [(2, 0), (2, 3), (5, 3)]
# (2, 3) powtarza dwójkę z (2, 0) w wierszu i z (5, 3) w kolumnie
```

## Ograniczenia

- `board` ma zawsze 9 napisów po 9 znaków, a każdy znak to cyfra od `1` do `9` albo `.`.
- Plansza ma stały rozmiar, więc wystarczy przejść po jej 81 polach raz albo kilka razy. Za to
  porównywanie każdego pola z każdym innym to już niepotrzebnie dużo pracy.
