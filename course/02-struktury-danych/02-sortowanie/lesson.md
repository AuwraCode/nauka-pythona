# Sortowanie i parametr key

Ranking graczy, produkty od najtańszego, słowa alfabetycznie — sortowanie to jedna z najczęstszych
operacji na danych. Python ma do niego dwa narzędzia i jeden parametr, który robi całą różnicę: `key`.

## `sorted()` i `.sort()`

```python
numbers = [3, 1, 4, 1, 5]
sorted(numbers)                 # [1, 1, 3, 4, 5] — NOWA lista
numbers                         # [3, 1, 4, 1, 5] — oryginał bez zmian
sorted(numbers, reverse=True)   # [5, 4, 3, 1, 1] — malejąco

numbers.sort()                  # sortuje w miejscu i zwraca None
numbers                         # [1, 1, 3, 4, 5]
```

| | `sorted(x)` | `x.sort()` |
|---|---|---|
| wynik | nowa lista | `None` |
| oryginał | bez zmian | posortowany |
| działa na | dowolnej kolekcji — `sorted("kot")` → `['k', 'o', 't']` | tylko na liście |

Oba przyjmują te same parametry: `reverse=True` i `key=...`. W funkcjach, które nie mają zmieniać
argumentów, używaj `sorted()`.

## Jak Python porównuje wartości

Liczby porównuje według wartości, a napisy — znak po znaku, według kodów znaków:

| porównanie | wynik | dlaczego |
|---|---|---|
| `"kot" < "lis"` | `True` | `"k"` jest przed `"l"` |
| `"kot" < "kotek"` | `True` | początek się zgadza, a krótszy napis jest „mniejszy” |
| `"Zebra" < "apple"` | `True` | wielkie litery mają mniejsze kody niż małe |
| `"10" < "9"` | `True` | to napisy, nie liczby: decyduje `"1"` < `"9"` |

Polskie litery mają kody większe niż `z`, więc lądują na końcu:

```python
sorted(["kot", "Ala", "ćma", "zebra"])
# ['Ala', 'kot', 'zebra', 'ćma']
sorted([3, "a"])
# TypeError: '<' not supported between instances of 'str' and 'int'
```

## Parametr `key` — krok po kroku

`key` to funkcja, którą Python wywołuje **raz dla każdego elementu**. Elementy są sortowane według
wyników tej funkcji, ale w wyniku lądują oryginalne elementy:

```python
def last_letter(word):
    return word[-1]

sorted(["kot", "pies", "ryba"], key=last_letter)
# ['ryba', 'pies', 'kot']
```

| element | `last_letter(element)` |
|---|---|
| `"kot"` | `"t"` |
| `"pies"` | `"s"` |
| `"ryba"` | `"a"` |

Klucze w kolejności rosnącej to `"a"`, `"s"`, `"t"` — stąd `['ryba', 'pies', 'kot']`.
Zwróć uwagę na zapis `key=last_letter` **bez nawiasów**: przekazujesz samą funkcję, a Python
wywoła ją później.

Jako klucz świetnie sprawdzają się też funkcje wbudowane:

```python
sorted(["hipopotam", "kot", "mysz"], key=len)
# ['kot', 'mysz', 'hipopotam']
sorted([-5, 3, -1], key=abs)
# [-1, 3, -5]
sorted(["banan", "Cytryna", "ananas"])
# ['Cytryna', 'ananas', 'banan']
sorted(["banan", "Cytryna", "ananas"], key=str.lower)
# ['ananas', 'banan', 'Cytryna']
```

`str.lower` to zwykła metoda `lower` zapisana tak, żeby dało się ją przekazać jako funkcję:
`str.lower("ALA")` działa tak samo jak `"ALA".lower()`.

`min()` i `max()` też przyjmują `key`. Przy remisie zwracają **pierwszy** pasujący element:

```python
max(["kot", "lis", "mysz"], key=len)
# 'mysz'
min(["kot", "lis", "mysz"], key=len)
# 'kot' — "kot" i "lis" mają po 3 litery, wygrywa pierwszy
```

Często zobaczysz też zapis `key=lambda word: word[-1]` — `lambda` to krótka funkcja bez nazwy,
zapisana w jednej linii. Dokładnie omawia ją moduł 03; w tym zadaniu wystarczą zwykłe funkcje z `def`.

## Sortowanie jest stabilne

Elementy z **równym** kluczem zachowują kolejność, w jakiej były na wejściu:

```python
sorted(["ccc", "a", "bb", "d"], key=len)
# ['a', 'd', 'bb', 'ccc'] — "a" przed "d", jak na wejściu
```

## Kilka kryteriów naraz

Klucz może zwracać kilka wartości naraz, zapisanych w nawiasach: `(len(word), word)`. Taki zapis
to **krotka** — dokładnie omawia ją następna lekcja. Tu wystarczy wiedzieć, że krotki porównuje się
element po elemencie, jak słowa w słowniku:

| porównanie | wynik | dlaczego |
|---|---|---|
| `(3, "kot") < (4, "pies")` | `True` | `3 < 4` — drugi element nie ma już znaczenia |
| `(3, "kot") < (3, "lis")` | `True` | remis `3 == 3`, więc decyduje `"kot" < "lis"` |
| `(3, "pies") < (3, "kot")` | `False` | remis, a `"pies"` jest po `"kot"` |

```python
def by_length_then_alpha(word):
    return (len(word), word)

sorted(["pies", "kot", "mysz", "lis"], key=by_length_then_alpha)
# ['kot', 'lis', 'mysz', 'pies']
```

### Jedno kryterium malejąco, drugie rosnąco

Weź produkty zapisane jako małe listy `[nazwa, cena]` — `product[0]` to nazwa, a `product[1]` cena.
Chcesz je ułożyć od najdroższego, a przy tej samej cenie alfabetycznie. `reverse=True` odwraca
**wszystkie** kryteria naraz, więc nazwy też wyjdą od końca alfabetu:

```python
products = [
    ["mleko", 3.5], ["chleb", 4.0], ["masło", 7.0], ["jajka", 4.0]
]

def price_then_name(product):
    return (product[1], product[0])

sorted(products, key=price_then_name, reverse=True)
# [['masło', 7.0], ['jajka', 4.0], ['chleb', 4.0],
#  ['mleko', 3.5]] — "jajka" przed "chleb"?!
```

**Sposób 1:** zaneguj kryterium liczbowe. Największa cena daje najmniejszy klucz, a nazwy dalej
sortują się rosnąco:

```python
def price_desc_name_asc(product):
    return (-product[1], product[0])

sorted(products, key=price_desc_name_asc)
# [['masło', 7.0], ['chleb', 4.0], ['jajka', 4.0], ['mleko', 3.5]]
```

**Sposób 2:** wykorzystaj stabilność — posortuj dwa razy, najpierw według kryterium **pomocniczego**,
potem według głównego. Drugie sortowanie nie rusza kolejności remisów ustalonej przez pierwsze
(`reverse=True` też zachowuje stabilność). Ten sposób działa również wtedy, gdy kryterium nie da się
zanegować, np. dla napisów:

```python
def name(product):
    return product[0]

def price(product):
    return product[1]

step1 = sorted(products, key=name)
# [['chleb', 4.0], ['jajka', 4.0], ['masło', 7.0], ['mleko', 3.5]]
step2 = sorted(step1, key=price, reverse=True)
# [['masło', 7.0], ['chleb', 4.0], ['jajka', 4.0], ['mleko', 3.5]]
```

## Typowe błędy

**Przypisanie wyniku `.sort()`** — metoda sortuje w miejscu i zwraca `None`:

```python
prices = [4.5, 1.2, 3.0]
prices = prices.sort()      # ❌ prices to teraz None
prices.sort()               # ✅ albo: prices = sorted(prices)
```

**`.sort()` na argumencie funkcji** — funkcja po cichu psuje kolejność listy, którą dostała:

```python
def smallest_two(values):
    values.sort()           # ❌ lista wywołującego zostaje posortowana
    return values[:2]

def smallest_two(values):
    ordered = sorted(values)   # ✅ sortujesz kopię, values bez zmian
    return ordered[:2]
```

**Wywołanie funkcji w `key`** — `key` potrzebuje funkcji, a nie jej wyniku:

```python
# ❌ TypeError: len() takes exactly one argument (0 given)
sorted(words, key=len())
# ✅
sorted(words, key=len)
```

**Napisy bez ujednolicenia wielkości liter** — wielkie litery wygrywają z małymi:

```python
# ❌ ['Cytryna', 'ananas', 'banan']
sorted(["banan", "Cytryna", "ananas"])
# ✅ ['ananas', 'banan', 'Cytryna']
sorted(["banan", "Cytryna", "ananas"], key=str.lower)
```

**`reverse=True` przy kilku kryteriach** — odwraca wszystkie, także to, które miało zostać rosnące
(przykład z produktami wyżej). Zaneguj kryterium liczbowe albo posortuj dwa razy.

## Zadanie

Napisz trzy funkcje. Żadna z nich nie może zmieniać listy, którą dostaje — testy to sprawdzają.
Funkcje pomocnicze dla parametru `key` możesz nazwać, jak chcesz.

1. **`median(numbers)`** — mediana listy liczb: środkowy element po posortowaniu, a przy parzystej
   liczbie elementów średnia dwóch środkowych.
   `median([3, 1, 2])` → `2`, `median([4, 1, 3, 2])` → `2.5`, `median([5])` → `5`.
   Pusta lista → `ValueError`; argument, który nie jest listą (np. `None`, napis, liczba) → `TypeError`.
2. **`sort_words(words)`** — nowa lista słów od najkrótszego do najdłuższego; słowa tej samej długości
   alfabetycznie **bez względu na wielkość liter**:
   `sort_words(["pies", "Kot", "ara", "mysz"])` → `["ara", "Kot", "mysz", "pies"]`.
   Słowa, które różnią się tylko wielkością liter (np. `"ala"` i `"Ala"`), zostają w kolejności
   z listy wejściowej. Pusta lista → `[]`. Argument, który nie jest listą → `TypeError`.
3. **`leaderboard(players)`** — `players` to lista graczy zapisanych jako `[imię, punkty]`.
   Zwróć listę samych imion od najwyższego wyniku; przy remisie alfabetycznie:
   `leaderboard([["Ola", 50], ["Adam", 70], ["Ewa", 50]])` → `["Adam", "Ewa", "Ola"]`.
   Punkty mogą być ujemne i mieć część ułamkową. Pusta lista → `[]`.
   Argument, który nie jest listą, albo gracz, którego punkty nie są liczbą (`int` ani `float`,
   np. `"50"` albo `None`) → `TypeError`. Nie zmieniaj ani listy `players`, ani list w jej środku.
