# Generatory

Plik z logami serwera potrafi mieć kilka gigabajtów. `read()` albo `readlines()` próbują wczytać go
do pamięci w całości — program zwalnia albo się wywraca. Rozwiązaniem jest przetwarzanie **leniwe**:
bierzesz jeden element, obsługujesz go, bierzesz następny. W Pythonie służą do tego generatory.

## `yield` — funkcja, która oddaje wartości po kolei

Funkcja z `yield` w środku to **funkcja-generator**. Jej wywołanie niczego jeszcze nie liczy — zwraca
obiekt generatora, który wykonuje kod funkcji kawałek po kawałku, na żądanie:

```python
def countdown(n):
    print("start")
    while n > 0:
        yield n
        n -= 1
    print("koniec")


gen = countdown(3)
# nic się nie wypisuje — kod funkcji jeszcze nie ruszył
type(gen)            # <class 'generator'>
```

Kolejną wartość wyciąga z generatora funkcja `next()`. Generator wykonuje kod do najbliższego `yield`,
oddaje wartość i **zamraża się** w tym miejscu, razem ze wszystkimi zmiennymi:

| wywołanie | co się wykonuje | wynik |
|---|---|---|
| `next(gen)` | `print("start")`, warunek `3 > 0`, `yield 3` — pauza | wypisuje `start`, zwraca `3` |
| `next(gen)` | `n -= 1`, warunek `2 > 0`, `yield 2` — pauza | `2` |
| `next(gen)` | `n -= 1`, warunek `1 > 0`, `yield 1` — pauza | `1` |
| `next(gen)` | `n -= 1`, warunek `0 > 0` fałszywy, `print("koniec")`, koniec funkcji | wypisuje `koniec`, wyjątek `StopIteration` |

`StopIteration` to sygnał „więcej nie ma”. Pętla `for` wywołuje `next()` za Ciebie i sama kończy się
na tym sygnale — dlatego generatory zwykle po prostu przechodzi się pętlą:

```python
for value in countdown(2):
    print("pętla:", value)
# start
# pętla: 2
# pętla: 1
# koniec
```

## Generator działa tylko raz

Generator nie pamięta wartości, które już oddał. Gdy dojdzie do końca, jest **wyczerpany**:

```python
gen = countdown(3)
list(gen)   # [3, 2, 1] (i wypisuje start, koniec)
list(gen)   # [] — nic już nie zostało
```

Jeśli potrzebujesz danych dwa razy, wywołaj funkcję-generator jeszcze raz albo raz zamień wynik na listę.

## Wyrażenia generatorowe

Wyrażenie w nawiasach okrągłych wygląda jak list comprehension, ale tworzy generator:

```python
import sys

# milion liczb naraz w pamięci
squares_list = [x * x for x in range(1_000_000)]
# przepis na liczby, liczone na żądanie
squares_gen = (x * x for x in range(1_000_000))
# 8448728 — ponad 8 MB (sama lista, bez liczb)
sys.getsizeof(squares_list)
# 208 — tyle samo dla miliona i dla miliarda elementów
sys.getsizeof(squares_gen)
# gdy generator jest jedynym argumentem, nawiasy można pominąć
sum(x * x for x in range(1_000_000))
```

## Plik też jest leniwy

Obiekt pliku sam jest iteratorem: pętla `for line in file` czyta plik kawałkami (buforem) i oddaje linię
po linii — nawet z wielogigabajtowego pliku w pamięci jest naraz tylko mały fragment. Generator, który
opakowuje taki plik, jest równie leniwy:

```python
from pathlib import Path


def stripped_lines(path):
    with open(path, encoding="utf-8") as file:
        for line in file:
            yield line.rstrip("\n")


# plik jeszcze nie jest otwarty
lines = stripped_lines(Path("dziennik.txt"))
# 'poniedziałek' — dopiero teraz open() i odczyt pierwszej linii
next(lines)
next(lines)   # 'wtorek'
```

`with` w generatorze zamyka plik, gdy pętla dojdzie do końca (albo gdy generator zostanie porzucony
i usunięty z pamięci). Natomiast `read()`, `readlines()` i `read_text()` zawsze wczytują **cały** plik —
w generatorze też.

## Potoki generatorów — krok po kroku

Generatory łączy się w potok: każdy dostaje elementy od poprzedniego i oddaje je dalej. Żaden etap
nie pracuje „na zapas” — wartość przepływa przez cały potok dopiero wtedy, gdy ktoś o nią poprosi:

```python
def numbers():
    for n in [1, 2, 3, 4]:
        print(f"  numbers oddaje {n}")
        yield n


def evens(items):
    for n in items:
        if n % 2 == 0:
            print(f"  evens przepuszcza {n}")
            yield n


pipeline = evens(numbers())   # nic się nie wypisuje
next(pipeline)
#   numbers oddaje 1
#   numbers oddaje 2
#   evens przepuszcza 2
# -> 2
```

| krok | `numbers` | `evens` |
|---|---|---|
| `next(pipeline)` budzi `evens` | — | prosi o element |
| 1 | oddaje `1`, pauza | `1` nieparzyste — prosi o następny |
| 2 | oddaje `2`, pauza | `2` parzyste — `yield 2`, pauza |
| wynik | stoi przed `3` | `next(pipeline)` zwraca `2` |

Liczby `3` i `4` nie zostały nawet wygenerowane — dopiero kolejny `next(pipeline)` je pobierze.
Tak samo działa potok na pliku: żeby znaleźć dwa pierwsze błędy w logu, wystarczy przeczytać jego początek.

## Przydatne narzędzia

```python
from itertools import islice

# [5, 4] — tylko dwa pierwsze elementy (wypisuje start, bez koniec)
list(islice(countdown(5), 2))


def words(lines):
    for line in lines:
        # oddaje po kolei wszystkie elementy innego iterowalnego obiektu
        yield from line.split()

list(words(["Ala ma", "kota"]))   # ['Ala', 'ma', 'kota']
```

## Sprawdzanie argumentów w generatorze

Skoro kod funkcji-generatora rusza dopiero przy pierwszym `next()`, to sprawdzenie argumentów na jej
początku też wykona się dopiero wtedy:

```python
def squares(n):
    if n < 0:
        raise ValueError("n nie może być ujemne")
    for i in range(n):
        yield i * i


gen = squares(-1)   # brak błędu!
next(gen)           # ValueError: n nie może być ujemne — dopiero tutaj
```

Zwykle to nie przeszkadza (błąd i tak wyjdzie przy pierwszym użyciu), ale warto o tym wiedzieć,
gdy szukasz, skąd wziął się wyjątek. Testy w tym zadaniu pobierają elementy (`list(...)`, `next(...)`),
więc zadziałają z każdym z tych podejść.

## Typowe błędy

**Drugi przebieg po wyczerpanym generatorze** — za drugim razem pętla nie dostaje nic:

```python
errors = filter_errors(lines)
count = len(list(errors))   # np. 2
# ❌ generator już wyczerpany — pętla nie wykona się ani razu
for error in errors:
    print(error)
# ✅ lista, jeśli dane są potrzebne kilka razy
errors = list(filter_errors(lines))
```

**`return` zamiast `yield`** — `return` kończy funkcję na pierwszym elemencie:

```python
def first_words(lines):
    for line in lines:
        # ❌ first_words(["Ala ma kota", "Ola ma psa"]) -> 'Ala'
        return line.split()[0]


def first_words(lines):
    for line in lines:
        # ✅ list(first_words(["Ala ma kota", "Ola ma psa"]))
        #    -> ['Ala', 'Ola']
        yield line.split()[0]
```

**„Generator”, który i tak czyta wszystko** — `read_text()` wczytuje cały plik, zanim pierwszy `yield` cokolwiek odda:

```python
# ❌ cały plik w pamięci
for line in path.read_text(encoding="utf-8").splitlines():
    yield line
# ✅ linia po linii
with open(path, encoding="utf-8") as file:
    for line in file:
        yield line.rstrip("\n")
```

**Pobranie elementu za dużo** — warunek sprawdzany dopiero po pobraniu następnego elementu „połyka” go:

```python
def first_n(items, n):
    result = []
    for item in items:
        # ❌ żeby to sprawdzić, pętla pobrała już element n + 1 —
        # i go wyrzuca
        if len(result) == n:
            break
        result.append(item)
    return result

numbers = iter(range(10))
first_n(numbers, 3)   # [0, 1, 2]
next(numbers)         # 4 — trójka przepadła po drodze


def first_n(items, n):
    result = []
    if n == 0:
        return result
    for item in items:
        result.append(item)
        # ✅ koniec zaraz po dodaniu n-tego elementu —
        # następny zostaje w items
        if len(result) == n:
            break
    return result
```

**Zgubiona resztka po pętli** — gdy generator zbiera elementy w grupy, ostatnia grupa nie ma „następnej”,
która by ją zamknęła:

```python
def paragraphs(lines):
    current = []
    for line in lines:
        if line == "":
            if current:
                yield current
                current = []
        else:
            current.append(line)
    # ❌ bez tego: list(paragraphs(["a", "b", "", "c"])) -> [['a', 'b']]
    if current:      # ✅ [['a', 'b'], ['c']]
        yield current
```

## Zadanie: leniwa analiza logu

Logi serwera mają linie w formacie `DATA GODZINA POZIOM treść`, np.
`2026-11-29 10:00:02 ERROR Brak połączenia z bazą`. Napisz trzy **funkcje-generatory** (z `yield`),
które da się połączyć w potok:

```python
batched(filter_level(read_lines(path), "ERROR"), 2)
```

Testy sprawdzają, że to są generatory (`inspect.isgenerator`) i że są leniwe: dostają olbrzymi plik
z uszkodzonym końcem (do którego leniwy potok nigdy nie dotrze, jeśli pobierasz tylko pierwsze linie)
oraz iterator, który liczy, ile elementów z niego pobrano.

1. **`read_lines(path)`** — otwiera plik (`encoding="utf-8"`) i oddaje po kolei jego linie bez białych
   znaków **na końcu** (`rstrip()`), pomijając linie, które są wtedy puste. Początkowe wcięcie zostaje:
   `"  wcięcie\t\n"` → `"  wcięcie"`. Plik czytaj linia po linii — nigdy w całości.
   - `path` inne niż `Path` → `TypeError`; brak pliku → `FileNotFoundError` (wystarczy, że zgłosisz je
     najpóźniej przy pierwszym `next()`).
2. **`filter_level(lines, level)`** — dostaje dowolny iterowalny obiekt z liniami (listę, generator…)
   i oddaje tylko te, których **trzecie pole** (rozdzielone białymi znakami) jest dokładnie równe `level`.
   - Linie z mniej niż trzema polami pomiń. `"... INFO Wykryto słowo ERROR w treści"` nie pasuje do `"ERROR"`
     — liczy się poziom, nie treść.
   - Pobiera linie po jednej: żeby oddać pierwszą pasującą linię, nie może sięgnąć dalej niż do niej.
   - `level` spoza `("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")` (np. `"error"`, `""`) → `ValueError`;
     `level`, który nie jest napisem → `TypeError`. Stała `LEVELS` z tą krotką jest w kodzie startowym.
3. **`batched(items, size)`** — oddaje kolejne **listy** po `size` elementów z `items`; ostatnia może być krótsza:
   `list(batched(range(7), 3))` → `[[0, 1, 2], [3, 4, 5], [6]]`, `list(batched([], 3))` → `[]`.
   - Każda paczka to nowa lista.
   - Żeby oddać pierwszą paczkę, pobiera z `items` **dokładnie** `size` elementów — ani jednego więcej.
   - `size`, który nie jest `int` (np. `2.0`, `"3"`, `None`) → `TypeError`; `size < 1` → `ValueError`;
     `items` równe `None` → `TypeError` (Python zgłosi go sam przy próbie iteracji).
