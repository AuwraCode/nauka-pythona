# Moduł collections

Zliczanie, grupowanie, kolejka i rekord z nazwanymi polami — te wzorce pojawiały się w całym module.
Biblioteka standardowa ma na nie gotowe narzędzia w module `collections`. Wystarczy jedna linijka
na początku pliku (importy dokładnie omawia moduł 06):

```python
from collections import Counter, defaultdict, deque, namedtuple
```

## `Counter` — zliczanie bez pętli

`Counter` to słownik, który sam liczy wystąpienia elementów:

```python
votes = ["tak", "nie", "tak", "tak"]
counts = Counter(votes)      # Counter({'tak': 3, 'nie': 1})
counts["tak"]                # 3
counts["może"]               # 0 — brakujący klucz to 0, a nie KeyError
"może" in counts             # False — sam odczyt nie dodał klucza
counts.most_common(1)        # [('tak', 3)] — lista par od najczęstszego
Counter("banan")
# Counter({'a': 2, 'n': 2, 'b': 1}) — napis liczy się znak po znaku
```

Pętla z lekcji o słownikach (`counts[x] = counts.get(x, 0) + 1`) robi to samo — `Counter` zapisuje
ją w jednej linii. A ponieważ `Counter` to słownik, możesz porównywać go ze zwykłym słownikiem:
`Counter({"a": 1}) == {"a": 1}` to `True`.

### Dodawanie i odejmowanie — krok po kroku

Countery można dodawać i odejmować. Odejmowanie **zostawia tylko dodatnie liczby**:

```python
a = Counter("aab")    # {'a': 2, 'b': 1}
b = Counter("abc")    # {'a': 1, 'b': 1, 'c': 1}
a + b                 # Counter({'a': 3, 'b': 2, 'c': 1})
a - b                 # Counter({'a': 1})
```

| znak | w `a` | w `b` | `a - b` |
|---|---|---|---|
| `"a"` | 2 | 1 | 1 — zostaje |
| `"b"` | 1 | 1 | 0 — znika |
| `"c"` | 0 | 1 | -1 — znika |

Wynik `a - b` odpowiada więc na pytanie „czego w `a` jest więcej niż w `b` i o ile”.
`dict(counter)` zamienia Counter na zwykły słownik, a `counts.update(["nie"])` dolicza nowe elementy.

## `defaultdict` — słownik z wartością domyślną

Przy grupowaniu trzeba było pamiętać o `if key not in groups: groups[key] = []`. `defaultdict` robi to
sam: przy odczycie brakującego klucza wywołuje podaną funkcję i wstawia jej wynik.

```python
# list() tworzy pustą listę dla każdego nowego klucza
groups = defaultdict(list)
for word in ["ala", "bob", "adam"]:
    groups[word[0]].append(word)
dict(groups)                     # {'a': ['ala', 'adam'], 'b': ['bob']}
```

| `word` | `word[0]` | co się dzieje | `groups` po obrocie |
|---|---|---|---|
| `"ala"` | `"a"` | klucza nie ma → nowa pusta lista, potem `append` | `{'a': ['ala']}` |
| `"bob"` | `"b"` | klucza nie ma → nowa pusta lista, potem `append` | `{'a': ['ala'], 'b': ['bob']}` |
| `"adam"` | `"a"` | klucz jest → tylko `append` | `{'a': ['ala', 'adam'], 'b': ['bob']}` |

Inne częste warianty: `defaultdict(int)` do zliczania (`counter[x] += 1`, start od `0`)
i `defaultdict(set)` do unikalnych wartości w grupie (`unique[key].add(x)`).

Uwaga: **każdy** odczyt brakującego klucza go tworzy — nawet zwykłe sprawdzenie:

```python
groups["zzz"]       # [] — i od teraz "zzz" jest w słowniku
"zzz" in groups     # True
```

Dlatego z funkcji zwracaj zwykły słownik (`dict(groups)` albo dict comprehension) — wywołujący
spodziewa się `KeyError` dla brakującego klucza, a nie cichego dopisania.

## `deque` — kolejka z dwoma końcami

`list.pop(0)` jest powolne: po usunięciu pierwszego elementu lista przesuwa wszystkie pozostałe.
`deque` (czytaj „dek”) dodaje i usuwa z **obu** końców od razu:

```python
q = deque([1, 2, 3])
q.append(4)          # deque([1, 2, 3, 4])
q.appendleft(0)      # deque([0, 1, 2, 3, 4])
q.pop()              # 4
q.popleft()          # 0 — q to teraz deque([1, 2, 3])
```

Z parametrem `maxlen` deque pamięta tylko ostatnie elementy — po zapełnieniu `append` sam wyrzuca
najstarszy:

```python
last = deque(maxlen=3)
for x in range(5):
    last.append(x)
```

| `x` | `last` po `append` |
|---|---|
| 0 | `deque([0])` |
| 1 | `deque([0, 1])` |
| 2 | `deque([0, 1, 2])` — pełne |
| 3 | `deque([1, 2, 3])` — `0` wypadło |
| 4 | `deque([2, 3, 4])` — `1` wypadło |

To idealne „okno” na ostatnie pomiary. Na deque działają też `len`, `sum` i pętla `for`,
a `rotate(1)` przesuwa elementy w prawo „w kółko”: `deque([1, 2, 3, 4])` → `deque([4, 1, 2, 3])`.

## `namedtuple` — krotka z nazwanymi polami

W lekcji o krotkach funkcja zwracała `(min_x, min_y)` i trzeba było pamiętać, co jest pod którym
indeksem. `namedtuple` tworzy nowy typ krotki, której pola mają nazwy:

```python
Point = namedtuple("Point", ["x", "y"])   # nazwa typu i lista pól
p = Point(3, 4)
p                  # Point(x=3, y=4)
p.x                # 3 — dostęp po nazwie...
p[1]               # 4 — ...albo po indeksie, jak w zwykłej krotce
x, y = p           # rozpakowanie też działa
p == (3, 4)        # True — to nadal krotka
Point._fields      # ('x', 'y')
```

Jak każda krotka, namedtuple jest niezmienny. Zamiast zmieniać, tworzysz nowy obiekt przez `_replace`:

```python
p.x = 5               # AttributeError: can't set attribute
p._replace(x=10)      # Point(x=10, y=4) — nowy obiekt, p bez zmian
p._asdict()           # {'x': 3, 'y': 4}
```

Typ definiuj **raz, na poziomie modułu** (poza funkcjami), a w funkcjach tylko twórz jego obiekty.
Zgodnie z konwencją zmienna nazywa się tak samo jak typ podany w pierwszym argumencie (`Point`).

## Typowe błędy

**`Counter` na całym tekście zamiast na słowach** — napis liczy się znak po znaku, razem ze spacjami:

```python
# ❌ Counter({'a': 4, ' ': 2, 'l': 1, ...}) — litery i spacje
Counter("ala ma kota")
# ✅ Counter({'ala': 1, 'ma': 1, 'kota': 1})
Counter("ala ma kota".split())
```

**Wywołanie fabryki w `defaultdict`** — potrzebna jest funkcja, a nie gotowa pusta lista:

```python
# ❌ TypeError: first argument must be callable or None
groups = defaultdict(list())
# ✅
groups = defaultdict(list)
```

**`defaultdict` oddany na zewnątrz** — wywołujący po cichu dopisuje klucze zwykłym odczytem:

```python
def group_by_length(words):
    groups = defaultdict(list)
    for word in words:
        groups[len(word)].append(word)
    # ❌ groups[99] zwróci [] i doda klucz 99
    return groups
    # ✅ groups[99] to KeyError, jak w zwykłym słowniku
    return dict(groups)
```

**`list.pop(0)` jako kolejka** — każde wywołanie przesuwa całą listę:

```python
tasks = ["a", "b", "c"]
first = tasks.pop(0)             # ❌ przy długiej liście coraz wolniej
tasks = deque(["a", "b", "c"])
first = tasks.popleft()          # ✅ zawsze tak samo szybko
```

**Przypisanie do pola namedtuple:**

```python
p.x = 10                         # ❌ AttributeError: can't set attribute
p = p._replace(x=10)             # ✅ nowy punkt pod starą nazwą
```

## Zadanie

Napisz cztery krótkie funkcje — każda z innym narzędziem z `collections`. Import jest już w starterze.
Żadna funkcja nie zmienia danych, które dostaje.

1. **`missing_tiles(word, tiles)`** — masz płytki z literami (`tiles`) i chcesz ułożyć wyraz `word`.
   Zwróć słownik: litera → ilu płytek z tą literą brakuje. Gdy wszystkiego wystarczy — `{}`.
   `missing_tiles("banan", "nab")` → `{"a": 1, "n": 1}`, `missing_tiles("kot", "tokarka")` → `{}`.
   - Wielkość liter się nie liczy: `missing_tiles("Kot", "KTO")` → `{}`.
   - Spacje (w obu napisach) pomiń: `missing_tiles("ala ma kota", "")` →
     `{"a": 4, "l": 1, "m": 1, "k": 1, "o": 1, "t": 1}`.
   - `word` albo `tiles`, które nie są napisami → `TypeError`.
2. **`index_words(lines)`** — indeks słów: słownik słowo → rosnąca lista numerów linii, w których
   słowo występuje. Linie numeruj **od 1** (puste linie też mają swój numer), a słowa to wynik
   `line.lower().split()`. Numer linii trafia na listę najwyżej raz, nawet gdy słowo powtarza się
   w tej samej linii:
   `index_words(["Ala ma kota", "kot ma Alę", "ma ma"])` →
   `{"ala": [1], "ma": [1, 2, 3], "kota": [1], "kot": [2], "alę": [2]}`.
   - Zwróć **zwykły** słownik: odczyt słowa, którego nie ma w indeksie, ma zgłaszać `KeyError`.
   - Pusta lista → `{}`. `lines`, które nie jest listą, albo linia, która nie jest napisem → `TypeError`.
3. **`moving_average(values, window)`** — średnia krocząca: lista średnich z każdych `window`
   **kolejnych** wartości, liczonych tylko z pełnych okien:
   `moving_average([1, 2, 3, 4, 5], 3)` → `[2.0, 3.0, 4.0]` (średnie z 1–3, 2–4 i 3–5).
   - `window` większe niż długość listy (także dla pustej listy) → `[]`.
   - `window` mniejsze niż 1 → `ValueError`; `window`, które nie jest typu `int`, albo `values`,
     które nie jest listą → `TypeError`.
4. **`summarize(values)`** — podsumowanie niepustej listy liczb jako namedtuple **`Stats`** z polami
   `minimum`, `maximum` i `mean` (dokładnie w tej kolejności):
   `summarize([3, 1, 2])` → `Stats(minimum=1, maximum=3, mean=2.0)`.
   Zdefiniuj `Stats` samodzielnie, raz, na poziomie modułu. Testy sprawdzają wartości i nazwy pól —
   zwykła krotka nie wystarczy.
   - Pusta lista → `ValueError`; argument, który nie jest listą → `TypeError`.
