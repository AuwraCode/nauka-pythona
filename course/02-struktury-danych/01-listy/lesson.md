# Listy: metody, wycinki i kopie

W module 01 lista pojawiła się w pigułce: nawiasy kwadratowe, `append`, `len`, indeksy i pętla `for`.
Teraz pełny obraz: wycinki, metody, które dodają i usuwają elementy, oraz najważniejsza pułapka —
różnica między **kopią** listy a drugą **nazwą** dla tej samej listy.

## Tworzenie i indeksy

```python
numbers = [3, 1, 4, 1, 5]
mixed = ["Ala", 25, True, None]   # w jednej liście mogą być różne typy
empty = []
letters = list("abc")
# ['a', 'b', 'c'] — list() zamienia kolekcję na listę
list(range(4))                    # [0, 1, 2, 3]
```

Indeksy działają tak samo jak w napisach: od `0` z lewej albo od `-1` z prawej. W przeciwieństwie
do napisu listę **można zmieniać** — także pojedynczy element:

```python
numbers[0]       # 3
numbers[-1]      # 5
numbers[1] = 10  # numbers to teraz [3, 10, 4, 1, 5]
numbers[5]       # IndexError: list index out of range
```

## Wycinki — krok po kroku

Wycinek `items[start:stop:step]` bierze elementy od `start` do `stop` (bez niego) — dokładnie jak
w napisach i w `range`. Wynik to zawsze **nowa lista**. Dla `items = [10, 20, 30, 40, 50]`:

| zapis | wynik | co się dzieje |
|---|---|---|
| `items[1:3]` | `[20, 30]` | indeksy 1 i 2 |
| `items[:2]` | `[10, 20]` | dwa pierwsze |
| `items[2:]` | `[30, 40, 50]` | od indeksu 2 do końca |
| `items[-2:]` | `[40, 50]` | dwa ostatnie |
| `items[::2]` | `[10, 30, 50]` | co drugi element |
| `items[::-1]` | `[50, 40, 30, 20, 10]` | odwrócona kolejność |
| `items[:]` | `[10, 20, 30, 40, 50]` | kopia całej listy |
| `items[3:100]` | `[40, 50]` | wycinek „za daleko” nie zgłasza błędu |
| `items[10:]` | `[]` | start poza listą — pusta lista |

Listy skleja `+`, a `*` powtarza — oba operatory też tworzą nową listę:

```python
items[:2] + items[-2:]   # [10, 20, 40, 50]
[0] * 3                  # [0, 0, 0]
```

Indeksy w wycinku mogą być wyliczone: `items[i:i + 2]` to dwa elementy, zaczynając od `i`.
Razem z `range(start, stop, step)` (np. `range(0, 10, 3)` → 0, 3, 6, 9) pozwala to przejść
po liście większymi krokami.

## Metody, które zmieniają listę

```python
numbers = [3, 1, 4]
numbers.append(1)
# [3, 1, 4, 1] — dopisz na końcu
numbers.insert(0, 9)
# [9, 3, 1, 4, 1] — wstaw tak, żeby nowy element miał indeks 0
numbers.extend([5, 9])
# [9, 3, 1, 4, 1, 5, 9] — dopisz wszystkie elementy innej listy
last = numbers.pop()
# last == 9, numbers == [9, 3, 1, 4, 1, 5]
first = numbers.pop(0)
# first == 9, numbers == [3, 1, 4, 1, 5]
numbers.remove(1)
# [3, 4, 1, 5] — usuwa tylko PIERWSZE wystąpienie
del numbers[0]
# [4, 1, 5] — usuwa element pod indeksem
```

Metody, które tylko odczytują:

```python
numbers = [3, 4, 1, 5]
numbers.index(4)   # 1    — indeks pierwszego wystąpienia
numbers.count(1)   # 1    — liczba wystąpień
4 in numbers       # True
7 in numbers       # False
```

Uważaj na przypadki brzegowe — część metod zgłasza błąd, a część nie:

| wywołanie | wynik |
|---|---|
| `[].pop()` | `IndexError: pop from empty list` |
| `[1, 2].pop(5)` | `IndexError: pop index out of range` |
| `[1, 2].remove(3)` | `ValueError: list.remove(x): x not in list` |
| `[1, 2].index(3)` | `ValueError: list.index(x): x not in list` |
| `[1, 2].insert(100, 3)` | **bez błędu**: `[1, 2, 3]` — za duży indeks oznacza „na końcu” |

### Metody zmieniające listę zwracają `None`

`append`, `insert`, `extend`, `remove` i `sort` zmieniają listę **w miejscu** i nic nie zwracają.
Wyjątkiem jest `pop`, który oddaje usunięty element:

```python
numbers = [3, 4]
result = numbers.append(5)   # numbers == [3, 4, 5], ale result to None
removed = numbers.pop()      # removed == 5
```

## Zmienna to etykieta — kopia a referencja

Przypisanie `b = a` **nie kopiuje** listy. Nazwa `b` staje się drugą etykietą przyklejoną do tej
samej listy. Prześledź to krok po kroku:

```python
a = [1, 2, 3]
b = a          # ta sama lista pod drugą nazwą
c = a.copy()   # nowa lista z tymi samymi elementami
b.append(4)
c.append(5)
```

| po linii | `a` | `b` | `c` |
|---|---|---|---|
| `a = [1, 2, 3]` | `[1, 2, 3]` | — | — |
| `b = a` | `[1, 2, 3]` | `[1, 2, 3]` — ta sama lista co `a` | — |
| `c = a.copy()` | `[1, 2, 3]` | `[1, 2, 3]` | `[1, 2, 3]` — osobna lista |
| `b.append(4)` | `[1, 2, 3, 4]` | `[1, 2, 3, 4]` | `[1, 2, 3]` |
| `c.append(5)` | `[1, 2, 3, 4]` | `[1, 2, 3, 4]` | `[1, 2, 3, 5]` |

Zmiana przez `b` jest widoczna przez `a`, bo to jeden obiekt. Operator `is` sprawdza właśnie to,
czy dwie nazwy wskazują **ten sam** obiekt, a `==` — czy zawartość jest równa:

```python
a is b    # True  — jedna lista, dwie nazwy
a is c    # False — dwie różne listy
a == c    # False — [1, 2, 3, 4] i [1, 2, 3, 5] mają inną zawartość
```

Kopię zrobisz na trzy sposoby: `a.copy()`, `a[:]` albo `list(a)` — wszystkie działają tak samo.

### Kopia płytka i listy w listach

`copy()` kopiuje tylko „pierwszy poziom”. Jeśli w liście są inne listy, kopia dostaje **te same**
listy wewnętrzne:

```python
grid = [[1, 2], [3, 4]]
grid_copy = grid.copy()
grid_copy[0].append(99)
grid    # [[1, 2, 99], [3, 4]] — wewnętrzna lista jest wspólna!
```

Pełną („głęboką”) kopię zrobi `copy.deepcopy(grid)` po dopisaniu na początku pliku `import copy`
(importy dokładnie omawia moduł 06). W tej lekcji wystarczą listy płaskie.

## Listy w funkcjach

Parametr funkcji to też tylko etykieta. Funkcja, która dostaje listę, dostaje **ten sam obiekt** —
jeśli go zmieni, zmiana będzie widoczna na zewnątrz:

```python
def add_bonus(scores):
    scores.append(100)      # zmienia listę, którą dostała

my_scores = [50, 70]
add_bonus(my_scores)
my_scores                   # [50, 70, 100]
```

Dlatego funkcja powinna wybrać jeden z dwóch stylów i trzymać się go:

1. **Zwraca nową listę** i nie rusza argumentu — jak wycinki albo `+`.
2. **Zmienia listę w miejscu** i zwraca `None` albo informację o zmianie — jak `append` czy `pop`.

Jeśli zadanie nie mówi inaczej, funkcje w tym kursie mają **nie zmieniać** swoich argumentów — testy
to sprawdzają. Bezpieczny wzorzec: najpierw kopia, potem zmiany na kopii.

```python
def with_bonus(scores):
    result = scores.copy()
    result.append(100)
    return result

my_scores = [50, 70]
with_bonus(my_scores)       # [50, 70, 100]
my_scores                   # [50, 70] — bez zmian
```

## Typowe błędy

**Przypisanie wyniku metody, która zmienia listę** — `append` zwraca `None`, więc lista „znika”:

```python
playlist = ["intro", "hit"]
playlist = playlist.append("outro")   # ❌ playlist to teraz None
playlist.append("outro")              # ✅ append zmienia listę w miejscu
```

**Usuwanie elementów w pętli `for` po tej samej liście** — po każdym usunięciu elementy przesuwają się
w lewo, a pętla przeskakuje jeden z nich:

```python
numbers = [-1, -2, 3, -4]
for n in numbers:
    if n < 0:
        # ❌ zostaje [-2, 3] — liczba -2 została przeskoczona
        numbers.remove(n)

numbers = [-1, -2, 3, -4]
kept = []
for n in numbers:
    if n >= 0:
        # ✅ nowa lista: [3]
        kept.append(n)
```

Jeśli lista musi zmienić się w miejscu, iteruj po jej kopii: `for n in numbers[:]:`.

**`b = a` zamiast kopii** — „zapasowa” lista zmienia się razem z oryginałem:

```python
backup = playlist           # ❌ to ta sama lista
backup = playlist.copy()    # ✅ osobna lista
```

**`remove` albo `index` dla elementu, którego nie ma** — oba zgłaszają `ValueError`:

```python
playlist.remove("bonus")  # ❌ ValueError, jeśli "bonus" nie ma na liście
if "bonus" in playlist:   # ✅ najpierw sprawdź
    playlist.remove("bonus")
```

**Lista list zrobiona przez `*`** — powstaje kilka etykiet dla jednego wiersza:

```python
# ❌ grid[0][0] = 1 daje [[1, 0, 0], [1, 0, 0]]
grid = [[0] * 3] * 2
# ✅ każdy obrót tworzy nowy wiersz: [[1, 0, 0], [0, 0, 0]]
grid = []
for _ in range(2):
    grid.append([0] * 3)
```

Nazwa `_` to konwencja dla zmiennej pętli, której nie używasz.

## Zadanie

Napisz cztery funkcje. Każda z nich dla argumentu `items`, który nie jest listą (np. napis albo `None`),
zgłasza `TypeError` — napisy też mają wycinki, więc bez sprawdzenia `isinstance` funkcja
przepuściłaby je po cichu.

1. **`rotate(items, k)`** — zwraca **nową** listę przesuniętą o `k` pozycji w lewo: pierwsze `k`
   elementów trafia na koniec. `rotate([1, 2, 3, 4, 5], 2)` → `[3, 4, 5, 1, 2]`.
   - `k` większe od długości liczy się „w kółko”: `rotate([1, 2, 3], 4)` → `[2, 3, 1]` (przyda się `%`).
   - Ujemne `k` przesuwa w prawo: `rotate([1, 2, 3, 4, 5], -1)` → `[5, 1, 2, 3, 4]`.
   - Pusta lista → `[]` (uwaga: `k % 0` to `ZeroDivisionError`).
   - Zawsze zwracaj nową listę — także dla `k = 0` — a listy wejściowej nie zmieniaj.
   - `k`, które nie jest typu `int` (np. `"1"`, `1.5`, `None`) → `TypeError`.
2. **`chunk(items, size)`** — dzieli listę na kolejne kawałki po `size` elementów (ostatni może być
   krótszy) i zwraca listę tych kawałków: `chunk([1, 2, 3, 4, 5], 2)` → `[[1, 2], [3, 4], [5]]`.
   - `chunk([1, 2, 3], 5)` → `[[1, 2, 3]]`, `chunk([], 3)` → `[]`.
   - `size` mniejsze niż 1 → `ValueError`; `size`, które nie jest typu `int` → `TypeError`.
   - Lista wejściowa zostaje bez zmian.
3. **`move_item(items, source, target)`** — zwraca **nową** listę, w której element spod indeksu
   `source` przeniesiono tak, żeby w wyniku stał pod indeksem `target`; pozostałe elementy zachowują
   kolejność. `move_item(["a", "b", "c", "d"], 0, 2)` → `["b", "c", "a", "d"]`,
   `move_item(["a", "b", "c", "d"], 3, 0)` → `["d", "a", "b", "c"]`.
   - Oba indeksy muszą być z zakresu od `0` do `len(items) - 1`. W każdym innym przypadku — także dla
     ujemnych indeksów i pustej listy — zgłoś `IndexError`. Sprawdź to samodzielnie: `insert` nigdy
     nie zgłasza błędu, a `pop` przyjmuje indeksy ujemne.
   - Lista wejściowa zostaje bez zmian.
4. **`remove_all(items, value)`** — usuwa z listy `items` **w miejscu** wszystkie wystąpienia `value`
   i zwraca liczbę usuniętych elementów. To jedyna funkcja w zadaniu, która ma zmieniać przekazaną listę:

   ```python
   numbers = [1, 2, 1, 3, 1]
   remove_all(numbers, 1)   # 3
   numbers                  # [2, 3]
   ```

   Jeśli `value` nie ma na liście, zwróć `0` i niczego nie zmieniaj. Porównuj zwykłym `==`:
   napis `"1"` to nie liczba `1`.
