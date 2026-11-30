# Argumenty funkcji

W poprzedniej lekcji każdy argument trafiał do parametru według kolejności. Python daje więcej
możliwości: argumenty nazwane, wartości domyślne i parametry, które zbierają dowolnie wiele argumentów.

## Argumenty pozycyjne i nazwane

```python
def describe_book(title, author, year):
    return f"{title} ({author}, {year})"

# pozycyjnie
describe_book("Lalka", "Prus", 1890)
# z nazwami — kolejność dowolna
describe_book(year=1890, title="Lalka", author="Prus")
# mieszane: najpierw pozycyjne
describe_book("Lalka", year=1890, author="Prus")
```

Wszystkie trzy wywołania zwracają `'Lalka (Prus, 1890)'`. Argumenty nazwane czyta się łatwiej,
zwłaszcza gdy funkcja ma kilka parametrów tego samego typu — w `resize(800, 600)` trzeba zgadywać,
co jest szerokością, a w `resize(width=800, height=600)` widać to od razu.

Zasada: najpierw pozycyjne, potem nazwane. `describe_book(title="Lalka", "Prus", 1890)` to
`SyntaxError: positional argument follows keyword argument`.

## Wartości domyślne

Parametr z wartością domyślną można przy wywołaniu pominąć:

```python
def greet(name, greeting="Cześć", punctuation="!"):
    return f"{greeting}, {name}{punctuation}"

greet("Ala")                    # 'Cześć, Ala!'
greet("Ala", "Dzień dobry")     # 'Dzień dobry, Ala!'
greet("Ala", punctuation="?")
# 'Cześć, Ala?' — środkowy parametr pominięty
```

Parametry z wartością domyślną muszą stać po tych bez niej: `def f(a=1, b):` to
`SyntaxError: parameter without a default follows parameter with a default`.

## Pułapka: mutowalna wartość domyślna — krok po kroku

Wartość domyślna jest obliczana **raz** — w chwili wykonania `def`, a nie przy każdym wywołaniu.
Dla liczb i napisów nie ma to znaczenia, ale lista jest jedna i ta sama dla wszystkich wywołań:

```python
def add_item(item, items=[]):
    items.append(item)
    return items

add_item("chleb")   # ['chleb']
add_item("mleko")   # ['chleb', 'mleko'] — skąd tu chleb?!
```

| moment | co się dzieje | lista domyślna |
|---|---|---|
| `def add_item(...)` | Python tworzy **jedną** pustą listę i zapamiętuje ją w funkcji | `[]` |
| `add_item("chleb")` | `items` to ta lista; `append` dopisuje do niej | `['chleb']` |
| `add_item("mleko")` | `items` to **ta sama** lista | `['chleb', 'mleko']` |

Zapamiętaną listę widać w atrybucie funkcji: `add_item.__defaults__` to teraz `(['chleb', 'mleko'],)`.
Rozwiązanie to `None` jako znacznik „nie podano” i nowa lista tworzona w ciele funkcji:

```python
def add_item(item, items=None):
    if items is None:
        # nowa lista przy każdym wywołaniu bez argumentu items
        items = []
    items.append(item)
    return items

add_item("chleb")   # ['chleb']
add_item("mleko")   # ['mleko']
```

Bezpieczne wartości domyślne to wartości niezmienne: liczby, napisy, `True`/`False`, `None` i krotki.
Listy, słowniki i zbiory przekazuj zawsze przez `None`.

## `*args` — dowolnie wiele argumentów pozycyjnych

Gwiazdka przed parametrem zbiera wszystkie **nadmiarowe** argumenty pozycyjne w krotkę:

```python
def total(*prices):
    return sum(prices)

total()              # 0    — prices == ()
total(5)             # 5    — prices == (5,)
total(5, 10, 2.5)    # 17.5 — prices == (5, 10, 2.5)
```

Nazwa `args` to tylko zwyczaj — liczy się gwiazdka. Adnotacja `*prices: float` znaczy
„każdy z tych argumentów to float”.

## `**kwargs` — dowolnie wiele argumentów nazwanych

Dwie gwiazdki zbierają nadmiarowe argumenty nazwane w słownik — w kolejności, w jakiej je podano:

```python
def make_profile(name, **details):
    profile = {"name": name}
    for key, value in details.items():
        profile[key] = value
    return profile

make_profile("Ala", age=30, city="Kraków")
# {'name': 'Ala', 'age': 30, 'city': 'Kraków'}
```

## Jak Python przypisuje argumenty — krok po kroku

```python
def report(title, *values, sep=", ", **options):
    ...

report("Wyniki", 3, 5, 8, sep=" | ", color="red", bold=True)
```

1. Argumenty pozycyjne wypełniają zwykłe parametry od lewej: `title = "Wyniki"`.
2. Pozostałe argumenty pozycyjne trafiają do `*values`.
3. Argumenty nazwane trafiają do parametrów o tej samej nazwie: `sep = " | "`.
4. Nazwane, dla których nie ma parametru, trafiają do `**options`.

| parametr | wartość |
|---|---|
| `title` | `'Wyniki'` |
| `values` | `(3, 5, 8)` |
| `sep` | `' \| '` |
| `options` | `{'color': 'red', 'bold': True}` |

Zwróć uwagę na `sep`: stoi **po** `*values`, więc nie da się go podać pozycyjnie — każdy argument
pozycyjny zostałby wciągnięty do `values`. Taki parametr nazywa się **tylko nazwany** (*keyword-only*).

## Parametry tylko nazwane: sama gwiazdka

Jeśli nie potrzebujesz `*args`, a chcesz wymusić podawanie opcji z nazwą, wstaw w nagłówku samą gwiazdkę:

```python
def format_weight(grams, *, unit="g", decimals=0):
    value = grams / 1000 if unit == "kg" else grams
    return f"{value:.{decimals}f} {unit}"

format_weight(1500)                          # '1500 g'
format_weight(1500, unit="kg", decimals=1)   # '1.5 kg'
format_weight(1500, "kg")
# TypeError: format_weight() takes 1 positional argument
#            but 2 were given
```

Wywołanie `format_weight(1500, "kg", 1)` byłoby nieczytelne, a z nazwami od razu widać, co znaczy
każda wartość. Przy okazji: w `{value:.{decimals}f}` precyzja formatu pochodzi ze zmiennej.

## Rozpakowanie przy wywołaniu

Gwiazdki działają też w drugą stronę: przy wywołaniu `*` rozpakowuje listę na argumenty pozycyjne,
a `**` — słownik na argumenty nazwane:

```python
numbers = [5, 10, 2.5]
total(*numbers)
# to samo co total(5, 10, 2.5) → 17.5

settings = {"unit": "kg", "decimals": 1}
format_weight(1500, **settings)
# to samo co format_weight(1500, unit="kg", decimals=1) → '1.5 kg'
```

## Błędy przy wywołaniu

Gdy argumenty nie pasują do nagłówka, Python sam zgłasza `TypeError`:

```python
describe_book("Lalka")
# TypeError: describe_book() missing 2 required positional arguments:
#            'author' and 'year'
describe_book("Lalka", "Prus", 1890, pages=500)
# TypeError: describe_book() got an unexpected keyword argument 'pages'
describe_book("Lalka", "Prus", title="Lalka")
# TypeError: describe_book() got multiple values for argument 'title'
```

## Typowe błędy

**Słownik jako wartość domyślna** — ta sama pułapka co z listą:

```python
# ❌ jeden słownik dla wszystkich wywołań
def count_word(word, counts={}):
    counts[word] = counts.get(word, 0) + 1
    return counts

count_word("kot")
# {'kot': 1}
count_word("pies")
# {'kot': 1, 'pies': 1} — kot został z poprzedniego wywołania

# ✅ nowy słownik, gdy nic nie podano
def count_word(word, counts=None):
    if counts is None:
        counts = {}
    counts[word] = counts.get(word, 0) + 1
    return counts
```

**`if not items` zamiast `if items is None`** — pusta lista od wywołującego też jest „fałszywa”,
więc zostaje po cichu podmieniona na nową:

```python
basket = []
add_item("chleb", basket)
# ❌ z `if not items:` basket nadal == [] — chleb trafił
#    do innej, nowej listy
# ✅ z `if items is None:` basket == ['chleb']
```

**Lista zamiast rozpakowanych argumentów** — bez gwiazdki cała lista to jeden argument:

```python
numbers = [5, 10, 2.5]
# ❌ TypeError: unsupported operand type(s) for +: 'int' and 'list'
total(numbers)
# ✅ 17.5
total(*numbers)
```

**Argument nazwany przed pozycyjnym:**

```python
# ❌ SyntaxError: positional argument follows keyword argument
greet(greeting="Hej", "Ala")
# ✅ 'Hej, Ala!'
greet("Ala", greeting="Hej")
```

**Opcja podana pozycyjnie** — przy kilku parametrach domyślnych łatwo trafić w nie ten, o który chodziło
(dlatego opcje warto robić tylko nazwanymi):

```python
greet("Ala", "?")               # ❌ '?, Ala!' — "?" trafiło do greeting
greet("Ala", punctuation="?")   # ✅ 'Cześć, Ala?'
```

## Zadanie: sklep internetowy

Napisz trzy funkcje. W kodzie startowym **dwa nagłówki trzeba poprawić** — szczegóły niżej.
Adnotacje typów dopisz według uznania; w tej lekcji testy ich nie sprawdzają.

1. **`format_price(amount, *, currency="zł", decimals=2)`** — cena jako napis: liczba z `decimals`
   miejscami po przecinku, spacja i waluta. `format_price(12.5)` → `"12.50 zł"`,
   `format_price(12.5, currency="EUR")` → `"12.50 EUR"`, `format_price(1999.9, decimals=0)` → `"2000 zł"`.
   - `currency` i `decimals` mają być **tylko nazwane** — w kodzie startowym brakuje gwiazdki.
     Po poprawce `format_price(12.5, "EUR")` zgłosi `TypeError` bez żadnego dodatkowego kodu.
   - `amount`, który nie jest liczbą (`int` albo `float`, ale nie `bool`) → `TypeError`.
   - `decimals`, który nie jest typu `int` (np. `1.5`, `"2"`, `None` albo `True`) → `TypeError`;
     ujemny `decimals` → `ValueError`.
2. **`build_url(base, *segments, **params)`** — adres strony sklejony z trzech części:
   - `base` bez ukośników na końcu: dla `"https://sklep.pl/"` początek adresu to `"https://sklep.pl"`;
   - każdy segment ścieżki doklejony po `/`, bez ukośników na swoich brzegach:
     `build_url("https://sklep.pl/", "/kategorie/", "/rtv/")` → `"https://sklep.pl/kategorie/rtv"`.
     Segment może być napisem albo liczbą całkowitą: `build_url("https://sklep.pl", "produkty", 42)`
     → `"https://sklep.pl/produkty/42"`;
   - parametry po znaku `?`, w kolejności podania, w postaci `klucz=wartość` rozdzielonej `&`:
     `build_url("https://sklep.pl", "szukaj", q="laptop", page=2)` → `"https://sklep.pl/szukaj?q=laptop&page=2"`.
     Parametr o wartości `None` pomiń; jeśli nie zostanie żaden parametr, adres nie ma znaku `?`;
   - bez segmentów i parametrów wynik to sama baza. Znaków specjalnych (spacji, polskich liter)
     nie musisz kodować.

   `base`, który nie jest napisem → `TypeError`; `base` pusty albo złożony z samych ukośników
   (`""`, `"/"`) → `ValueError`; segment, który nie jest napisem ani `int` (np. `None`, `4.5`, `True`)
   → `TypeError`.
3. **`add_tag(tag, tags=None)`** — dopisuje tag do listy i zwraca tę listę:
   - tag zapisz bez spacji na brzegach i małymi literami: `"  Data Science "` → `"data science"`;
   - tagu, który już jest na liście, nie dopisuj drugi raz;
   - jeśli wywołujący poda listę (także pustą), dopisz do **niej** — jego lista ma się zmienić;
   - bez argumentu `tags` każde wywołanie zaczyna od **nowej** pustej listy: po `add_tag("python")`
     wywołanie `add_tag("sql")` zwraca `["sql"]`. Nagłówek w kodzie startowym ma `tags=[]` —
     to pułapka z tej lekcji, popraw go.

   `tag`, który nie jest napisem → `TypeError`; tag pusty po usunięciu spacji (`""`, `"   "`) →
   `ValueError`, a podana lista zostaje bez zmian.
