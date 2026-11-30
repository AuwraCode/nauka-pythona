# Hetmany

Hetman w szachach atakuje wszystkie pola w swoim wierszu, w swojej kolumnie i na obu swoich
przekątnych — na dowolną odległość. Na szachownicy `n × n` trzeba ustawić `n` hetmanów tak, żeby
żaden nie atakował innego; w każdym wierszu stoi więc dokładnie jeden. Napisz funkcję
`count_queens(n)`, która zwraca, na ile sposobów da się to zrobić. Dla `n = 0` jest jeden sposób:
pusta plansza.

Napisz też funkcję `first_solution(n)`, która zwraca jedno ustawienie jako listę `queens` długości
`n`: `queens[row]` to numer kolumny hetmana w wierszu `row` (wiersze i kolumny numerujemy od 0).
Spośród wszystkich ustawień zwróć najmniejsze leksykograficznie, czyli to, które byłoby pierwsze
po posortowaniu ich przez `sorted`: decyduje pierwszy element, przy remisie drugi i tak dalej.
Gdy żadnego ustawienia nie ma, zwróć `None`; dla `n = 0` zwróć pustą listę.

## Przykłady

```python
count_queens(3)     # → 0
count_queens(6)     # → 4
count_queens(8)     # → 92
first_solution(4)   # → [1, 3, 0, 2]
# wiersz 0:  . H . .
# wiersz 1:  . . . H
# wiersz 2:  H . . .
# wiersz 3:  . . H .
# Drugie ustawienie dla n = 4 to [2, 0, 3, 1] — większe, bo 2 > 1.
first_solution(3)   # → None
first_solution(0)   # → []
```

## Ograniczenia

- `0 ≤ n ≤ 9` — zawsze liczba całkowita, nie trzeba tego sprawdzać.
- Stawiaj hetmany po kolei i porzucaj ustawienie, gdy tylko pojawi się konflikt (nawroty).
  Przejrzenie wszystkich nⁿ rozstawień po jednym hetmanie w wierszu to dla `n = 9` prawie
  400 milionów możliwości — za dużo.
