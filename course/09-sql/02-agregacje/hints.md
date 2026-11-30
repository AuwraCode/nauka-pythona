## Podpowiedź 1

W każdym zapytaniu zacznij od `FROM orders WHERE status = 'paid'` — anulowane zamówienia
odrzucasz, zanim cokolwiek policzysz. W `sales_summary` wystarczy jedno zapytanie z czterema
agregatami i `fetchone()`; wynik rozpakuj do czterech zmiennych i zbuduj z nich słownik.

## Podpowiedź 2

Pusty zbiór: `COUNT` daje 0, a `SUM`, `AVG` i `MAX` dają `None`. Dla `"revenue"` potrzebujesz
`0.0` — pomoże `COALESCE(SUM(amount), 0)` (albo warunek w Pythonie). `ROUND(x, 2)` z `NULL`
zwraca `NULL`, więc średnia sama zostanie `None`.

## Podpowiedź 3

W `revenue_by_category` i `top_customers` grupuj po kategorii albo kliencie, a sortuj po aliasie
agregatu: `ORDER BY revenue DESC, category`. W `frequent_customers` warunek „co najmniej
`min_orders` zamówień” dotyczy grupy, więc trafia do `HAVING COUNT(*) >= ?`.
