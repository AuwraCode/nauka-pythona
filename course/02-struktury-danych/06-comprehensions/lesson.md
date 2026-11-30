# List, dict i set comprehensions

Bardzo wiele pętli wygląda tak samo: pusta lista, pętla, `append`. Comprehension zapisuje ten wzorzec
w jednej linii — i często czyta się go łatwiej niż pętlę, bo od razu widać, **co** powstaje.

## Od pętli do comprehension — krok po kroku

```python
squares = []
for n in range(5):
    squares.append(n * n)
# squares == [0, 1, 4, 9, 16]

squares = [n * n for n in range(5)]   # to samo w jednej linii
```

Te same części, tylko w innej kolejności:

| część | w pętli | w comprehension |
|---|---|---|
| pojemnik na wynik | `squares = []` | nawiasy `[ ]` |
| co dopisać | `squares.append(n * n)` | `n * n` — na samym początku |
| po czym iterować | `for n in range(5):` | `for n in range(5)` — po wyrażeniu |

Czytaj to jak zdanie: „lista `n * n` dla każdego `n` z `range(5)`”.

## Filtrowanie: `if` na końcu

Warunek na końcu decyduje, **czy** element trafi do wyniku:

```python
[n for n in range(10) if n % 2 == 0]           # [0, 2, 4, 6, 8]
words = ["Ala", "ma", "kota"]
[w.upper() for w in words if len(w) > 2]       # ['ALA', 'KOTA']
```

## Przekształcanie warunkowe: `if`/`else` na początku

Wyrażenie warunkowe (`x if warunek else y`) na początku decyduje, **co** trafi do wyniku — dla każdego
elementu:

```python
numbers = [3, -1, 4, -5]
[n for n in numbers if n > 0]
# [3, 4] — filtr: mniej elementów
[n if n > 0 else 0 for n in numbers]
# [3, 0, 4, 0] — tyle samo elementów, ujemne zamienione na 0
["parzysta" if n % 2 == 0 else "nieparzysta" for n in range(3)]
# ['parzysta', 'nieparzysta', 'parzysta']
```

## Dict comprehension

Nawiasy klamrowe i para `klucz: wartość` na początku:

```python
prices = {"chleb": 4.5, "masło": 7.0, "mleko": 3.2}
{name: price * 2 for name, price in prices.items()}
# {'chleb': 9.0, 'masło': 14.0, 'mleko': 6.4}
{name: price for name, price in prices.items() if price < 5}
# {'chleb': 4.5, 'mleko': 3.2}
{word: len(word) for word in ["kot", "pies"]}
# {'kot': 3, 'pies': 4}
```

Gdy ten sam klucz pojawi się kilka razy, zostaje **ostatnia** wartość:

```python
{len(w): w for w in ["kot", "pies", "lis"]}
# {3: 'lis', 4: 'pies'} — "kot" nadpisany przez "lis"
```

## Set comprehension

Nawiasy klamrowe, ale bez dwukropka — powstaje zbiór, więc powtórzenia znikają same:

```python
{w.lower() for w in ["Kot", "kot", "KOT", "pies"]}
# {'kot', 'pies'} — kolejność może być inna
{len(w) for w in ["kot", "pies", "lis", "koń"]}
# {3, 4}
```

## Comprehension z kilkoma `for`

Kolejne `for` w comprehension czyta się **od lewej do prawej, tak jak zagnieżdżone pętle**:

```python
pairs = [(x, y) for x in range(2) for y in range(3)]
# to samo co:
pairs = []
for x in range(2):
    for y in range(3):
        pairs.append((x, y))
# [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)]
```

Dzięki temu łatwo „spłaszczyć” macierz zapisaną jako lista wierszy:

```python
matrix = [[1, 2, 3], [4, 5, 6]]
[n for row in matrix for n in row]
# [1, 2, 3, 4, 5, 6]
[row[0] for row in matrix]
# [1, 4] — pierwszy element każdego wiersza
```

Comprehension może też stać **wewnątrz** innego — wtedy każdy obrót zewnętrznego tworzy osobną listę:

```python
[[n * 10 for n in row] for row in matrix]
# [[10, 20, 30], [40, 50, 60]]
[[i * j for j in range(1, 4)] for i in range(1, 4)]
# [[1, 2, 3], [2, 4, 6], [3, 6, 9]]
grid = [[0] * 3 for _ in range(2)]
# dwa NIEZALEŻNE wiersze (porównaj z lekcją o listach)
```

`enumerate` działa w comprehension jak w pętli — na przykład indeksy wszystkich liter `"a"`:

```python
[i for i, ch in enumerate("banan") if ch == "a"]   # [1, 3]
```

## `any()` i `all()`

`any` sprawdza, czy **choć jeden** element jest prawdziwy, a `all` — czy **wszystkie**:

```python
numbers = [3, -1, 4]
any([n < 0 for n in numbers])
# True — jest liczba ujemna
all([n < 0 for n in numbers])
# False — nie wszystkie są ujemne
any([])
# False — w pustej liście nic nie jest prawdziwe
all([])
# True — w pustej liście nic nie łamie warunku
```

Wewnątrz `any()`, `all()` i `sum()` nawiasy kwadratowe można pominąć: `any(n < 0 for n in numbers)`.
Taki zapis to **wyrażenie generatorowe** — działa jak comprehension, ale nie buduje całej listy
w pamięci (więcej w module 06). Przykład: `sum(n * n for n in range(4))` → `14`.

Przydaje się to przy sprawdzaniu danych **przed** właściwym comprehension — w samym comprehension
nie da się zgłosić wyjątku:

```python
def total_length(words):
    if not all(isinstance(w, str) for w in words):
        raise TypeError("wszystkie elementy muszą być napisami")
    return sum(len(w) for w in words)
```

## Kiedy zostać przy pętli

Comprehension ma budować wynik. Jeśli potrzebujesz `print`, kilku kroków na element albo więcej niż
dwóch `for`/`if` naraz — zwykła pętla będzie czytelniejsza.

## Typowe błędy

**`if`/`else` na końcu** — na końcu może stać tylko filtr bez `else`:

```python
# ❌ SyntaxError
[n for n in numbers if n > 0 else 0]
# ✅ wyrażenie warunkowe idzie na początek
[n if n > 0 else 0 for n in numbers]
```

**Odwrócona kolejność `for`** — pierwsze `for` to pętla zewnętrzna:

```python
# ❌ NameError: name 'row' is not defined
[n for n in row for row in matrix]
# ✅ najpierw wiersz, potem element wiersza
[n for row in matrix for n in row]
```

Jeśli zmienna `row` istnieje gdzieś wcześniej w kodzie, błędu nie będzie — tylko po cichu zły wynik.

**Comprehension dla efektu ubocznego** — powstaje lista, której nikt nie potrzebuje:

```python
# ❌ wypisuje, ale tworzy listę [None, None, ...]
[print(x) for x in items]
# ✅ zwykła pętla
for x in items:
    print(x)
```

**Powtarzalny klucz w dict comprehension** — zostaje tylko ostatnia wartość, reszta ginie bez błędu:

```python
# ❌ {3: 'lis', 4: 'pies'} — "kot" zgubiony
{len(w): w for w in ["kot", "pies", "lis"]}
# ✅ {'kot': 3, 'pies': 4, 'lis': 3} — klucze się nie powtarzają
{w: len(w) for w in ["kot", "pies", "lis"]}
```

**Lista list przez `*` zamiast comprehension:**

```python
grid = [[0] * 3] * 2                  # ❌ dwa razy ten sam wiersz
grid = [[0] * 3 for _ in range(2)]    # ✅ każdy obrót tworzy nowy wiersz
```

## Zadanie

Napisz trzy funkcje. Każdą da się zakończyć jednym comprehension — ale testy sprawdzają tylko wyniki,
więc pętla też zostanie zaliczona. Żadna funkcja nie zmienia danych, które dostaje.

1. **`unique_domains(emails)`** — **zbiór** domen (część po `@`, zamieniona na małe litery) z listy
   adresów: `unique_domains(["ala@Example.com", "bob@example.com", "ewa@poczta.pl"])` →
   `{"example.com", "poczta.pl"}`. Pusta lista → `set()`.
   - Adres bez znaku `@` albo z więcej niż jednym `@` → `ValueError` (wystarczy jeden zły adres na liście).
   - `emails`, które nie jest listą, albo element listy, który nie jest napisem → `TypeError`.
2. **`letter_positions(text)`** — słownik: litera → rosnąca lista indeksów, pod którymi występuje
   w `text`: `letter_positions("banan")` → `{"b": [0], "a": [1, 3], "n": [2, 4]}`.
   - Wielkość liter się nie liczy: kluczem jest mała litera, a `"A"` i `"a"` trafiają pod ten sam klucz.
   - Znaki, które nie są literami (`isalpha()` zwraca `False`), nie są kluczami, ale nadal zajmują
     swoje indeksy: `letter_positions("Ala ma")` → `{"a": [0, 2, 5], "l": [1], "m": [4]}`.
   - Pusty napis albo napis bez liter → `{}`. Argument, który nie jest napisem → `TypeError`.
3. **`transpose(matrix)`** — macierz (lista wierszy, każdy wiersz to lista) z zamienionymi wierszami
   i kolumnami: `transpose([[1, 2, 3], [4, 5, 6]])` → `[[1, 4], [2, 5], [3, 6]]`.
   - Pusta macierz `[]` oraz macierz z samych pustych wierszy (`[[], []]`) → `[]`.
   - Wiersze różnej długości → `ValueError`.
   - `matrix`, które nie jest listą, albo wiersz, który nie jest listą (np. liczba albo krotka) → `TypeError`.
