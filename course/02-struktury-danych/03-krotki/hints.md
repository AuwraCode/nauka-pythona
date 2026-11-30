## Podpowiedź 1

W `distance` najpierw sprawdź oba punkty przez `isinstance(a, tuple)`. Potem rozpakuj je:
`x1, y1 = a` i `x2, y2 = b` — jeśli krotka ma inną liczbę elementów, `ValueError` zgłosi się sam.
Odległość to `((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5`.

## Podpowiedź 2

W `path_length` potrzebujesz par sąsiednich punktów. Najwygodniej da je `zip(points, points[1:])` —
rozpakuj każdą parę w nagłówku pętli (`for start, end in ...`) i dodawaj `distance(start, end)` do
akumulatora zaczynającego się od `0.0`. Dla listy z jednym punktem pętla nie wykona się ani razu.

## Podpowiedź 3

W `bounding_box` rozpakuj pierwszy punkt do czterech zmiennych naraz: `min_x, min_y = points[0]`
i `max_x, max_y = points[0]`. Potem przejdź pętlą `for x, y in points:` i aktualizuj każdą z nich
przez `min(...)` albo `max(...)`. Na końcu zwróć `(min_x, min_y), (max_x, max_y)`.
