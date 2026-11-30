# Szukanie w obróconej liście

Tablica odjazdów pokazuje godziny kursów od najbliższego: po ostatnim wieczornym kursie lista wraca
do pierwszego porannego. Tak powstaje lista **obrócona** — posortowana rosnąco lista różnych liczb
całkowitych, w której kilka początkowych elementów przeniesiono na koniec, na przykład
`[5, 7, 12, 18, 20, 23]` → `[18, 20, 23, 5, 7, 12]`. Obrót może być też zerowy — wtedy lista jest
po prostu posortowana.

Napisz dwie funkcje:

- `find_rotation(numbers)` — zwraca indeks najmniejszego elementu, czyli miejsce, w którym zaczyna
  się pierwotna posortowana lista. Dla pustej listy zwraca `-1`.
- `search_rotated(numbers, target)` — zwraca indeks elementu `target` albo `-1`, jeśli go w liście
  nie ma (w tym dla pustej listy).

Obie funkcje mają działać w czasie O(log n), czyli w każdym kroku odrzucać połowę przeszukiwanego
fragmentu, jak w wyszukiwaniu binarnym. Przejrzenie całej listy po kolei da dobre wyniki, ale nie
o to w tym zadaniu chodzi.

## Przykłady

```python
departures = [18, 20, 23, 5, 7, 12]
find_rotation(departures)       # → 3  (tam stoi 5)
search_rotated(departures, 7)   # → 4
search_rotated(departures, 6)   # → -1
find_rotation([5, 7, 12, 18])   # → 0  (obrót zerowy)
find_rotation([])               # → -1
search_rotated([], 3)           # → -1
```

## Ograniczenia

- `0 ≤ len(numbers) ≤ 100 000`; elementy są różnymi liczbami całkowitymi od -10⁹ do 10⁹,
  a lista to posortowana rosnąco lista obrócona o dowolną liczbę miejsc.
- `target` to dowolna liczba całkowita.
- Oczekiwana złożoność obu funkcji: O(log n).
