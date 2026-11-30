# Krotki i rozpakowywanie

Krotka (`tuple`) to uporządkowany ciąg wartości, podobny do listy — z jedną różnicą: **nie da się
jej zmienić**. Dzięki temu dobrze nadaje się na mały „rekord” o stałej budowie: punkt `(x, y)`,
para `(imię, wiek)` albo kilka wyników zwracanych naraz z funkcji.

## Tworzenie krotek

```python
point = (3, 4)
person = ("Ala", 25, "Kraków")
also_tuple = 3, 4
# (3, 4) — krotkę tworzą przecinki, nawiasy tylko porządkują zapis
single = (5,)    # krotka z jednym elementem: przecinek jest obowiązkowy
not_tuple = (5)  # to zwykłe 5 — nawiasy jak w działaniu matematycznym
empty = ()
```

Indeksy, wycinki, `len`, `in`, `count` i `index` działają tak samo jak w listach:

```python
point[0]       # 3
person[1:]     # (25, 'Kraków') — wycinek krotki to krotka
len(person)    # 3
point[0] = 10
# TypeError: 'tuple' object does not support item assignment
```

Krotka i lista o tej samej zawartości **nie są równe**, ale łatwo zamienić jedną na drugą:

```python
(1, 2) == [1, 2]    # False — różne typy
tuple([1, 2])       # (1, 2)
list((1, 2))        # [1, 2]
```

Kiedy co wybrać? **Lista** — dla kolekcji podobnych elementów, których liczba się zmienia (zakupy,
wyniki testów). **Krotka** — dla stałego zestawu pól, gdzie każda pozycja coś znaczy (`x` i `y`).

## Rozpakowywanie — krok po kroku

Krotkę (i każdą inną kolekcję) można „rozpakować” do kilku zmiennych naraz:

```python
x, y = point                 # x = 3, y = 4
name, age, city = person     # name = 'Ala', age = 25, city = 'Kraków'
```

Liczba nazw po lewej musi się zgadzać z liczbą elementów — inaczej Python zgłasza `ValueError`:

```python
a, b = (1, 2, 3)
# ValueError: too many values to unpack (expected 2, got 3)
a, b, c = (1, 2)
# ValueError: not enough values to unpack (expected 3, got 2)
```

Rozpakowanie pozwala zamienić wartości dwóch zmiennych bez zmiennej pomocniczej. Jak działa
`a, b = b, a` dla `a = 1` i `b = 2`?

1. Python **najpierw liczy prawą stronę** i tworzy krotkę `(b, a)`, czyli `(2, 1)`.
2. **Dopiero potem** rozpakowuje ją: `a = 2`, `b = 1`.

### Gwiazdka: „cała reszta”

Nazwa z gwiazdką zbiera wszystkie elementy, które nie trafiły do pozostałych nazw — zawsze jako **lista**:

```python
first, *rest = [1, 2, 3, 4]          # first = 1, rest = [2, 3, 4]
first, *middle, last = "Jan Maria Kowalski".split()
# first = 'Jan', middle = ['Maria'], last = 'Kowalski'
head, *tail = [7]
# head = 7, tail = [] — reszta może być pusta
```

## Rozpakowywanie w pętli, `enumerate` i `zip`

Gdy elementami listy są krotki, rozpakujesz je od razu w nagłówku pętli:

```python
pairs = [("Ala", 5), ("Bartek", 4)]
for name, grade in pairs:
    print(name, grade)      # Ala 5, potem Bartek 4
```

`enumerate` też daje krotki — pary `(indeks, element)`. Opcjonalny `start` zmienia pierwszy numer:

```python
list(enumerate("abc"))
# [(0, 'a'), (1, 'b'), (2, 'c')]
list(enumerate(["kot", "pies"], start=1))
# [(1, 'kot'), (2, 'pies')]
```

`zip` łączy kilka list w pary „element z pierwszej, element z drugiej” i kończy na najkrótszej:

```python
names = ["Ala", "Bartek", "Celina"]
grades = [5, 4, 3]
list(zip(names, grades))
# [('Ala', 5), ('Bartek', 4), ('Celina', 3)]
list(zip([1, 2, 3], "ab"))
# [(1, 'a'), (2, 'b')] — trzeci element nie ma pary
```

### Pary sąsiadów — krok po kroku

`zip(values, values[1:])` łączy każdy element z następnym. Dla temperatur z kolejnych dni:

```python
temps = [12, 15, 11, 18]
temps[1:]                     # [15, 11, 18]
list(zip(temps, temps[1:]))   # [(12, 15), (15, 11), (11, 18)]

for before, after in zip(temps, temps[1:]):
    change = after - before
```

| obrót | `before` | `after` | `change` |
|---|---|---|---|
| 1 | 12 | 15 | 3 |
| 2 | 15 | 11 | -4 |
| 3 | 11 | 18 | 7 |

Lista z `n` elementów daje `n - 1` par. Dla jednego elementu albo pustej listy pętla nie wykona się
ani razu, bo `zip` nie znajdzie żadnej pary.

## Kilka wartości z funkcji

Funkcja zawsze zwraca jedną wartość — ale może to być krotka. Przecinek w `return` wystarczy:

```python
def min_max(numbers):
    return min(numbers), max(numbers)

min_max([3, 1, 4])
# (1, 4)
low, high = min_max([3, 1, 4])
# low = 1, high = 4 — wywołujący od razu rozpakowuje wynik
```

Krotki można zagnieżdżać — i tak samo rozpakowywać:

```python
corners = ((0, 0), (5, 3))
(left, bottom), (right, top) = corners
# left = 0, bottom = 0, right = 5, top = 3
```

## Odległość punktów

Odległość między punktami `(x1, y1)` i `(x2, y2)` liczy się z twierdzenia Pitagorasa:
pierwiastek z `(x2 - x1)² + (y2 - y1)²`. Pierwiastek kwadratowy to potęga `** 0.5`:

```python
(3 ** 2 + 4 ** 2) ** 0.5   # 5.0 — odległość od (0, 0) do (3, 4)
2 ** 0.5                   # 1.4142135623730951
```

## Typowe błędy

**Krotka z jednym elementem bez przecinka** — same nawiasy nie tworzą krotki:

```python
sizes = ("XL")      # ❌ to napis 'XL', a nie krotka
sizes = ("XL",)     # ✅ krotka z jednym elementem
```

**Zła liczba nazw przy rozpakowaniu** — `ValueError`, gdy liczby się nie zgadzają:

```python
# ❌ ValueError: too many values to unpack
name, age = ("Ala", 25, "Kraków")
# ✅ nazwa _ oznacza „ta wartość mnie nie interesuje”
name, age, _ = ("Ala", 25, "Kraków")
```

**Próba zmiany krotki** — zamiast zmieniać, zbuduj nową:

```python
point = (3, 4)
# ❌ TypeError: 'tuple' object does not support item assignment
point[0] += 1
# ✅ nowa krotka (4, 4)
point = (point[0] + 1, point[1])
```

**Zamiana wartości „po kolei”** — po pierwszej linii stara wartość `a` przepada:

```python
a = b       # ❌ teraz obie zmienne mają wartość b
b = a
# ✅ prawa strona liczy się, zanim cokolwiek zostanie przypisane
a, b = b, a
```

**Porównanie krotki z listą** — `min_max([3, 1, 4]) == [1, 4]` to `False`, bo funkcja zwraca krotkę.
Porównuj z `(1, 4)`, a we własnych funkcjach zwracaj dokładnie taki typ, jakiego wymaga zadanie.

## Zadanie

Punkty na płaszczyźnie zapisujemy jako krotki `(x, y)`. Napisz trzy funkcje.

1. **`distance(a, b)`** — odległość między punktami `a` i `b` jako `float`:
   `distance((0, 0), (3, 4))` → `5.0`, `distance((1, 1), (1, 1))` → `0.0`.
   - Punkt, który nie jest krotką — także lista `[3, 4]`, napis albo `None` — → `TypeError`.
   - Krotka, która nie ma dokładnie dwóch współrzędnych (np. `(0, 0, 0)`, `(1,)`, `()`) → `ValueError`.
     Rozpakowanie `x1, y1 = a` zgłosi go samo.
2. **`path_length(points)`** — długość trasy prowadzącej przez kolejne punkty listy, czyli suma
   odległości między sąsiednimi punktami: `path_length([(0, 0), (3, 4), (3, 0)])` → `9.0` (5 + 4).
   - Mniej niż dwa punkty (lista z jednym punktem albo pusta) → `0.0`.
   - `points`, które nie jest listą (np. `None`, napis albo krotka punktów) → `TypeError`.
   - Odległości licz funkcją `distance` — wtedy zły punkt na trasie da te same błędy co w `distance`:
     `[(0, 0), [3, 4]]` → `TypeError`, `[(0, 0), (1, 2, 3)]` → `ValueError`.
3. **`bounding_box(points)`** — najmniejszy prostokąt o bokach równoległych do osi, który obejmuje
   wszystkie punkty. Zwróć go jako **krotkę dwóch krotek**: lewy dolny i prawy górny narożnik,
   `((min_x, min_y), (max_x, max_y))`.
   `bounding_box([(1, 5), (4, 2), (3, 8)])` → `((1, 2), (4, 8))`; jeden punkt `[(2, 3)]` →
   `((2, 3), (2, 3))`.
   - Pusta lista → `ValueError`; argument, który nie jest listą → `TypeError`.
   - Lista wejściowa zostaje bez zmian.
