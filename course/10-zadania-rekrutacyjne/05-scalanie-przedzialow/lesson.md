# Scalanie przedziałów

Kalendarz zapisuje zajęte terminy jako przedziały godzin `(start, end)` — `(9, 11)` to spotkanie
od 9:00 do 11:00. Terminy z kilku źródeł nakładają się na siebie i przychodzą w dowolnej kolejności.
Uporządkuj je i znajdź wolne okna w ciągu dnia.

## Zadanie

Przedział to krotka `(start, end)` liczb całkowitych, w której `start <= end`. Żadna z funkcji
nie zmienia listy, którą dostaje.

1. **`merge_intervals(intervals)`** — zwraca nową listę, w której nakładające się przedziały są
   scalone, posortowaną według początku przedziału:
   - przedziały, które się nakładają albo stykają, łączą się w jeden:
     `(1, 3)` i `(2, 6)` → `(1, 6)`, `(1, 4)` i `(4, 5)` → `(1, 5)`;
   - `(1, 2)` i `(3, 4)` nie mają wspólnego punktu, więc zostają osobno;
   - przedział zawarty w innym znika: `(1, 10)` i `(2, 5)` → `(1, 10)`;
   - lista wejściowa może być nieposortowana; `[]` → `[]`.

   ```python
   merge_intervals([(1, 3), (8, 10), (2, 6), (15, 18)])
   # [(1, 6), (8, 10), (15, 18)]
   ```
2. **`free_slots(busy, day_start, day_end)`** — zwraca posortowaną listę wolnych okien
   `(start, end)`: fragmentów dnia od `day_start` do `day_end`, których nie pokrywa żaden przedział
   z `busy`. Każde okno ma dodatnią długość.

   ```python
   free_slots([(12, 13), (9, 10), (10, 11)], 8, 17)
   # [(8, 9), (11, 12), (13, 17)]
   ```

   - bez zajętych terminów cały dzień jest wolny: `free_slots([], 8, 17)` → `[(8, 17)]`;
   - dzień zajęty w całości → `[]`.

Błędy:

- `intervals` albo `busy` nie jest listą → `TypeError`;
- przedział, w którym `start > end` → `ValueError`;
- `day_start > day_end` albo zajęty przedział, który wychodzi poza dzień (`start < day_start`
  lub `end > day_end`) → `ValueError`.
