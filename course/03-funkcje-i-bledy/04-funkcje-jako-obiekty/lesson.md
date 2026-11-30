# Funkcje jako obiekty

W Pythonie funkcja to wartość jak każda inna: można ją zapisać w zmiennej, włożyć do listy albo
słownika, przekazać jako argument i zwrócić z innej funkcji. Na tym opiera się sortowanie po kluczu,
`map`, `filter` — i dekoratory z ostatniej lekcji modułu.

## Funkcja to wartość

```python
def shout(text):
    return text.upper() + "!"

speak = shout       # bez nawiasów: druga nazwa dla tej samej funkcji
speak("hej")        # 'HEJ!'
speak is shout      # True
callable(speak)     # True — da się ją wywołać
callable("hej")     # False
```

Nawiasy decydują o wszystkim: `shout` to funkcja, a `shout("hej")` to jej **wynik**. Funkcjami są też
wbudowane `len`, `abs`, `int` czy `str`, a także metody wzięte prosto z typu:
`str.upper("ala")` znaczy to samo co `"ala".upper()` i daje `'ALA'`.

## Funkcja jako argument — krok po kroku

Funkcja, która przyjmuje albo zwraca inną funkcję, to **funkcja wyższego rzędu**:

```python
def apply_twice(func, value):
    return func(func(value))

apply_twice(shout, "hej")   # 'HEJ!!'
apply_twice(abs, -3)        # 3
```

Tak liczy się `apply_twice(shout, "hej")`:

| krok | wyrażenie | wynik |
|---|---|---|
| 1 | parametry: `func` to `shout`, `value` to `"hej"` | |
| 2 | `func(value)`, czyli `shout("hej")` | `'HEJ!'` |
| 3 | `func('HEJ!')`, czyli `shout('HEJ!')` | `'HEJ!!'` |

`apply_twice` nie wie, co robi `func` — wie tylko, że da się ją wywołać z jednym argumentem.

## `lambda` — funkcja w jednej linijce

`lambda parametry: wyrażenie` tworzy funkcję bez nazwy. Wynik wyrażenia jest zwracany automatycznie,
bez słowa `return`:

```python
apply_twice(lambda x: x + 10, 1)     # 21
apply_twice(lambda s: s * 2, "ab")   # 'abababab'
```

Lambda mieści **jedno wyrażenie**: bez pętli, przypisań i bloków `if` (wyrażenie warunkowe
`a if warunek else b` jest w porządku). Używaj jej tam, gdzie krótką funkcję od razu przekazujesz
jako argument. Gdy funkcja potrzebuje nazwy albo kilku linijek — napisz zwykłe `def`.

## Słownik funkcji zamiast `if`/`elif`

Funkcje można trzymać w słowniku i wybierać po kluczu. Zamiast długiego łańcucha
`if mode == ...: ... elif ...:` wystarczy jedno wyszukanie:

```python
TRANSFORMS = {
    "upper": str.upper,
    "lower": str.lower,
    "title": str.title,
    "reverse": lambda text: text[::-1],
}

def transform(text, mode):
    func = TRANSFORMS.get(mode)
    if func is None:
        raise ValueError(f"nieznany tryb: {mode!r}")
    return func(text)

transform("ala ma kota", "title")     # 'Ala Ma Kota'
transform("ala ma kota", "reverse")   # 'atok am ala'
transform("ala", "shout")
# ValueError: nieznany tryb: 'shout'
```

Nowy tryb to jedna nowa linijka w słowniku — kod funkcji `transform` się nie zmienia.

## `sorted(key=...)` od środka

Parametr `key` znasz z sortowania w module 02 — to po prostu funkcja. `sorted` wywołuje ją
**raz dla każdego elementu** i porównuje jej wyniki zamiast samych elementów:

```python
words = ["banan", "Kiwi", "jabłko", "fig"]
sorted(words)
# ['Kiwi', 'banan', 'fig', 'jabłko'] — wielkie litery przed małymi
sorted(words, key=str.lower)   # ['banan', 'fig', 'jabłko', 'Kiwi']
sorted(words, key=len)         # ['fig', 'Kiwi', 'banan', 'jabłko']
```

| element | klucz `len(element)` |
|---|---|
| `"banan"` | `5` |
| `"Kiwi"` | `4` |
| `"jabłko"` | `6` |
| `"fig"` | `3` |

Po kluczach kolejność to 3, 4, 5, 6 — stąd `['fig', 'Kiwi', 'banan', 'jabłko']`. Tak samo działają
`min` i `max`: `max(words, key=len)` to `'jabłko'`.

### Kilka kryteriów naraz

Klucz może zwracać krotkę. Krotki porównuje się element po elemencie, więc drugie kryterium
rozstrzyga remisy w pierwszym:

```python
products = [
    {"name": "mysz", "price": 49},
    {"name": "kabel", "price": 19},
    {"name": "pendrive", "price": 49},
    {"name": "etui", "price": 19},
]
cheapest_first = sorted(products, key=lambda p: (p["price"], p["name"]))
# etui (19), kabel (19), mysz (49), pendrive (49)

most_expensive_first = sorted(
    products, key=lambda p: (-p["price"], p["name"])
)
# mysz (49), pendrive (49), etui (19), kabel (19)
```

Minus odwraca kolejność **tylko ceny** — nazwy zostają alfabetycznie. `reverse=True` odwróciłoby oba
kryteria naraz. Sortowanie w Pythonie jest przy tym **stabilne**: elementy o identycznym kluczu zostają
w kolejności, w jakiej były na wejściu.

## `map` i `filter`

`map(func, items)` wywołuje `func` dla każdego elementu, a `filter(func, items)` zostawia tylko te
elementy, dla których `func` zwraca prawdę:

```python
prices = [10, 25, 40]
list(map(lambda p: p * 2, prices))            # [20, 50, 80]
list(map(str, [1, 2, 3]))                     # ['1', '2', '3']
list(filter(lambda p: p > 20, prices))        # [25, 40]
list(filter(str.isdigit, ["12", "x", "7"]))   # ['12', '7']
```

Obie są **leniwe**: zwracają obiekt, który liczy wyniki dopiero podczas przeglądania — i tylko raz:

```python
upper = map(str.upper, ["ala", "ola"])
upper          # <map object at 0x...> — jeszcze nic nie policzono
list(upper)    # ['ALA', 'OLA']
list(upper)    # [] — wyniki zostały już zużyte
```

To samo zapiszesz wyrażeniem listowym: `[p * 2 for p in prices]`, `[p for p in prices if p > 20]`.
Przy lambdach wyrażenia listowe są zwykle czytelniejsze; `map` i `filter` najlepiej wyglądają
z gotową funkcją: `map(str.strip, lines)`, `filter(str.isdigit, tokens)`.

## Funkcja, która zwraca funkcję

Z poprzedniej lekcji wiesz, że funkcja może zwrócić funkcję. Taki wynik od razu nadaje się do `map`,
`filter` albo `key`:

```python
def make_discount(percent):
    return lambda price: price * (100 - percent) / 100

ten_percent_off = make_discount(10)
ten_percent_off(100)                    # 90.0
list(map(make_discount(10), prices))    # [9.0, 22.5, 36.0]
```

Typ takich wartości opisuje adnotacja `Callable` z `collections.abc`: `Callable[[float], float]` to
„funkcja, która przyjmuje float i zwraca float”, a samo `Callable` — „dowolna funkcja”.

## Typowe błędy

**Wywołanie zamiast przekazania** — `key` ma dostać funkcję, a nie jej wynik:

```python
# ❌ TypeError: len() takes exactly one argument (0 given)
sorted(words, key=len())
# ✅ sorted samo wywoła len dla każdego elementu
sorted(words, key=len)
```

**`map` albo `filter` bez `list()`** — dostajesz leniwy obiekt zamiast listy, w dodatku jednorazowy:

```python
# ❌ <map object ...>, po jednym przejrzeniu — pusto
names = map(str.title, ["ala", "ola"])
# ✅ ['Ala', 'Ola']
names = list(map(str.title, ["ala", "ola"]))
```

**`return` w lambdzie** — lambda sama zwraca wynik swojego wyrażenia:

```python
# ❌ SyntaxError: invalid syntax
sorted(pairs, key=lambda pair: return pair[1])
# ✅
sorted(pairs, key=lambda pair: pair[1])
```

**`reverse=True` przy kilku kryteriach** — odwraca wszystkie kryteria naraz:

```python
sorted(products, key=lambda p: (p["price"], p["name"]), reverse=True)
# ❌ pendrive, mysz, kabel, etui — nazwy też od końca alfabetu
sorted(products, key=lambda p: (-p["price"], p["name"]))
# ✅ mysz, pendrive, etui, kabel — cena malejąco, nazwy rosnąco
```

**`.sort()` zamiast `sorted()`** — metoda przestawia listę w miejscu i zwraca `None`:

```python
# ❌ result to None, a words zostało przestawione
result = words.sort(key=len)
# ✅ nowa lista, words bez zmian
result = sorted(words, key=len)
```

## Zadanie: kalkulator i przetwarzanie list

Napisz cztery funkcje, które przyjmują albo zwracają inne funkcje.

1. **`apply_operation(a, op, b)`** — wynik operacji `op` na liczbach `a` i `b`. Dostępne operacje to
   `"+"`, `"-"`, `"*"`, `"/"`, `"max"` (większa z liczb) i `"min"` (mniejsza z liczb):
   `apply_operation(7, "/", 2)` → `3.5`, `apply_operation(3, "max", 8)` → `8`.
   Zapisz operacje w słowniku `OPERATIONS` (napis → funkcja dwóch argumentów), a w funkcji tylko
   wybierz właściwą — bez łańcucha `if`/`elif`.
   - `a` albo `b`, które nie są liczbą (`int` albo `float`, ale nie `bool`) → `TypeError`,
   - `op`, który nie jest napisem → `TypeError`,
   - nieznana operacja (np. `"%"`, `"plus"`, `""` albo `"MAX"`) → `ValueError` z komunikatem
     zaczynającym się od `nieznana operacja`, np. `nieznana operacja: '%'`,
   - dzielenie przez zero → `ZeroDivisionError` (wystarczy, że zgłosi go sam Python).
2. **`sort_words(words)`** — **nowa** lista słów (wejściowa zostaje bez zmian): najpierw najdłuższe,
   a słowa tej samej długości alfabetycznie, bez względu na wielkość liter:
   `sort_words(["kot", "Ala", "pies", "be"])` → `["pies", "Ala", "kot", "be"]`.
   Słowa o identycznym kluczu (np. `"ala"` i `"Ala"`) zostają w kolejności z wejścia — stabilne
   `sorted` zapewnia to samo. Pusta lista → `[]`.
   `words` równe `None` albo z elementem, który nie jest napisem → `TypeError`.
3. **`filter_map(items, predicate, transform)`** — lista wyników `transform(x)` dla tych elementów `x`
   z `items`, dla których `predicate(x)` jest prawdziwe, w oryginalnej kolejności:
   `filter_map([1, -2, 3, -4], lambda x: x > 0, lambda x: x * 10)` → `[10, 30]`,
   `filter_map(["3", "x", "12"], str.isdigit, int)` → `[3, 12]`. Użyj `map` i `filter`.
   `predicate` albo `transform`, które nie są funkcjami (sprawdź przez `callable`) → `TypeError`,
   także dla pustej listy. `items` równe `None` → `TypeError`.
4. **`pipeline(*funcs)`** — zwraca **funkcję jednego argumentu**, która przepuszcza wartość przez
   wszystkie funkcje od lewej do prawej: `pipeline(str.strip, str.lower)("  ABC ")` → `"abc"`,
   `pipeline(lambda x: x + 1, lambda x: x * 2)(3)` → `8`. Bez funkcji wartość wraca bez zmian:
   `pipeline()(42)` → `42`. Wynik `pipeline` sam jest funkcją, więc może być elementem kolejnego
   `pipeline`. Argument, który nie jest funkcją → `TypeError` zgłoszony **już przez `pipeline`**,
   a nie dopiero przy uruchomieniu zwróconej funkcji.
