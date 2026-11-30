## Podpowiedź 1

W każdym wierszu stoi dokładnie jeden hetman, więc ustawiaj je wiersz po wierszu. W bieżącym
wierszu próbuj kolumn od lewej do prawej; gdy pole nie jest atakowane, postaw hetmana i przejdź
do następnego wiersza. Gdy w wierszu nie ma już wolnego pola, wróć do poprzedniego wiersza
i przesuń tamtego hetmana dalej w prawo — to właśnie **nawroty** (ang. *backtracking*). Skoro
kolumny sprawdzasz od lewej, pierwsze pełne ustawienie, na które trafisz, jest najmniejsze
leksykograficznie.

## Podpowiedź 2

„Wróć do poprzedniego wiersza” najprościej zapisać **rekurencją**, czyli funkcją, która wywołuje
samą siebie dla mniejszego zadania. Każda rekurencja potrzebuje warunku stopu — przypadku, który
zwraca wynik bez dalszych wywołań:

```python
def countdown(k):
    if k == 0:                       # warunek stopu
        return [0]
    return [k] + countdown(k - 1)    # to samo zadanie, o krok mniejsze

countdown(3)   # → [3, 2, 1, 0]
```

Tutaj funkcja `place(row)` zwraca, na ile sposobów da się dokończyć ustawienie od wiersza `row`
w dół. Warunek stopu: `row == n` — wszystkie hetmany stoją, to jeden sposób. W przeciwnym razie
wynik to suma `place(row + 1)` po wszystkich bezpiecznych kolumnach. Hetmana stawiaj przed
wywołaniem i zdejmuj po nim, żeby kolejna kolumna zaczynała od tej samej sytuacji.

## Podpowiedź 3

Pole sprawdzisz w O(1) trzema zbiorami: zajętych kolumn, przekątnych `row - col` (ta wartość
jest stała wzdłuż przekątnej „\”) i przekątnych `row + col` (stała wzdłuż „/”).

```python
def count_queens(n):
    columns, diagonals, anti_diagonals = set(), set(), set()

    def place(row):
        if row == n:
            return 1
        total = 0
        for col in range(n):
            if ...:   # kolumna albo któraś przekątna zajęta
                continue
            ...       # dodaj col, row - col i row + col do zbiorów
            total += place(row + 1)
            ...       # usuń je ze zbiorów (nawrót)
        return total

    return place(0)
```

W `first_solution` funkcja pomocnicza może zwracać `True`, gdy ustawiła wszystkie hetmany —
wtedy od razu kończ, zamiast szukać dalej. Ustawienie trzymaj w liście (`append` przed
wywołaniem, `pop` przy nawrocie).
