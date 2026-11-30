# Zbiory

Zbiór (`set`) to kolekcja **unikalnych** elementów **bez kolejności**. Dwie cechy, dwa zastosowania:
pozbywanie się powtórzeń i błyskawiczne sprawdzanie, czy coś należy do kolekcji. Do tego dochodzą
operacje znane z matematyki: część wspólna, suma i różnica.

## Tworzenie zbiorów

```python
colors = {"czerwony", "zielony", "czerwony"}
len(colors)
# 2 — powtórzenie zniknęło
numbers = set([3, 1, 3, 2])
# {1, 2, 3} — set() zamienia kolekcję na zbiór
letters = set("banan")
# {'a', 'b', 'n'} — kolejność wyświetlania może być inna
empty = set()
# pusty zbiór — bo {} to pusty SŁOWNIK
```

Zbiór nie ma kolejności, więc nie ma też indeksów: `colors[0]` to
`TypeError: 'set' object is not subscriptable`. Kolejność, w jakiej pętla albo `print` pokazuje
elementy, jest przypadkowa i dla napisów **potrafi się zmieniać między uruchomieniami programu**.
Kiedy potrzebujesz przewidywalnej kolejności, użyj `sorted(zbiór)` — dostaniesz posortowaną listę:

```python
sorted({"Ola", "ewa", "Adam"})   # ['Adam', 'Ola', 'ewa']
```

## Dodawanie i usuwanie

```python
s = {1, 2}
s.add(3)          # {1, 2, 3}
s.add(2)          # {1, 2, 3} — 2 już było, nic się nie zmienia
s.remove(1)       # {2, 3}
s.remove(10)
# KeyError: 10 — remove zgłasza błąd, gdy elementu nie ma
s.discard(10)
# bez błędu — discard po cichu ignoruje brakujący element
s.update([4, 5])  # {2, 3, 4, 5} — dodaje wszystkie elementy kolekcji
```

## Szybkie `in`

`x in lista` sprawdza elementy po kolei — przy milionie elementów to nawet milion porównań.
Zbiór działa jak słownik bez wartości: z „odcisku” (hashu) elementu od razu wylicza miejsce,
w którym trzeba zajrzeć. Dlatego `x in zbiór` trwa tyle samo przy 10 i przy 10 milionach elementów.

| kolekcja | `x in kolekcja` | ile porównań przy 1 000 000 elementów |
|---|---|---|
| lista | sprawdza po kolei | do 1 000 000 |
| zbiór | zagląda od razu we właściwe miejsce | zwykle 1 |

Wniosek: jeśli w pętli wielokrotnie pytasz „czy to już było?”, trzymaj odpowiedź w zbiorze.

Ceną za szybkość jest to samo ograniczenie co przy kluczach słownika: elementy zbioru muszą być
**niezmienne**. Liczby, napisy i krotki — tak, listy — nie:

```python
{(1, 2), (1, 2)}
# {(1, 2)}
{[1, 2]}
# TypeError: cannot use 'list' as a set element
#            (unhashable type: 'list')
```

## Usuwanie duplikatów — krok po kroku

`list(set(items))` usuwa powtórzenia, ale gubi kolejność. Gdy kolejność pierwszych wystąpień
ma znaczenie, zbiór służy tylko za „pamięć” tego, co już było:

```python
items = ["b", "a", "b", "c", "a"]
seen = set()
result = []
for item in items:
    if item not in seen:
        seen.add(item)
        result.append(item)
# result == ['b', 'a', 'c']
```

| `item` | było już w `seen`? | `seen` po obrocie | `result` po obrocie |
|---|---|---|---|
| `"b"` | nie | `{'b'}` | `['b']` |
| `"a"` | nie | `{'a', 'b'}` | `['b', 'a']` |
| `"b"` | **tak** — pomijamy | `{'a', 'b'}` | `['b', 'a']` |
| `"c"` | nie | `{'a', 'b', 'c'}` | `['b', 'a', 'c']` |
| `"a"` | **tak** — pomijamy | `{'a', 'b', 'c'}` | `['b', 'a', 'c']` |

## Operacje na zbiorach

```python
a = {1, 2, 3, 4}
b = {3, 4, 5}
```

| operacja | zapis | wynik | znaczenie |
|---|---|---|---|
| suma | `a \| b` | `{1, 2, 3, 4, 5}` | w którymkolwiek |
| część wspólna | `a & b` | `{3, 4}` | w obu |
| różnica | `a - b` | `{1, 2}` | w `a`, ale nie w `b` |
| różnica | `b - a` | `{5}` | kolejność ma znaczenie! |
| różnica symetryczna | `a ^ b` | `{1, 2, 5}` | w dokładnie jednym z nich |
| podzbiór | `{1, 2} <= a` | `True` | każdy element jest też w `a` |

Operatory działają tylko między zbiorami: `a | [5]` to `TypeError`. Metody przyjmują dowolną
kolekcję: `a.union([5, 6])`, `a.intersection([2, 9])`, `a.difference([1])`. Operatory mają też wersje
„w miejscu”, które zmieniają zbiór po lewej stronie: `a |= b`, `a &= b`, `a -= b`.

Przykład z życia: kto był na obu spotkaniach, a kto tylko na pierwszym?

```python
monday = {"Ala", "Bartek", "Celina"}
friday = {"Bartek", "Darek"}
sorted(monday & friday)   # ['Bartek']
sorted(monday - friday)   # ['Ala', 'Celina']
```

## Typowe błędy

**`{}` jako pusty zbiór** — to pusty słownik, który nie ma metody `add`:

```python
visited = {}          # ❌ dict — visited.add("Kraków") to AttributeError
visited = set()       # ✅
```

**Liczenie na kolejność zbioru** — wynik „pierwszego” elementu jest przypadkowy:

```python
tags = {"python", "sql", "api"}
list(tags)[0]         # ❌ za każdym uruchomieniem może być inny
sorted(tags)[0]       # ✅ 'api' — kolejność ustalona przez sortowanie
```

**`remove` dla elementu, którego może nie być:**

```python
tags.remove("rust")   # ❌ KeyError: 'rust'
tags.discard("rust")  # ✅ bez błędu
```

**`set("kot")` zamiast zbioru z jednym napisem** — `set()` rozbija napis na znaki:

```python
animals = set("kot")      # ❌ {'k', 'o', 't'}
animals = {"kot"}         # ✅ zbiór z jednym napisem
```

**`in` na liście w pętli po dużych danych** — każde sprawdzenie przechodzi całą listę:

```python
# ❌ przy tysiącach słów każde `in` jest coraz droższe
banned = ["spam", "reklama", "promocja"]
# ✅ zbiór: `word in banned` od razu zna odpowiedź
banned = {"spam", "reklama", "promocja"}
```

## Zadanie

Napisz trzy funkcje. Żadna nie może zmieniać danych, które dostaje — testy to sprawdzają.

1. **`first_repeated(items)`** — pierwszy element, który pojawia się na liście **po raz drugi**,
   czytając od lewej. Jeśli nic się nie powtarza (także dla pustej listy) — `None`.
   `first_repeated([3, 1, 4, 1, 3])` → `1`, bo drugie `1` stoi wcześniej niż drugie `3`.
   Elementy porównuj dokładnie: `"Ala"` i `"ala"` to różne elementy.
   Argument, który nie jest listą (np. `None` albo napis) → `TypeError`. Elementy muszą dać się
   wrzucić do zbioru — lista w liście, np. `[[1], [1]]`, → `TypeError` (Python zgłosi go sam).

Dwie kolejne funkcje dostają sieć znajomych — słownik: imię → lista znajomych. Testy korzystają głównie
z tej sieci (w komunikatach nazywa się `network`):

```python
network = {
    "Ala": ["Bartek", "Celina"],
    "Bartek": ["Ala", "Celina", "Darek"],
    "Celina": ["Ala", "Bartek"],
    "Darek": ["Bartek"],
    "Ewa": [],
}
```

Na listach znajomych mogą trafić się powtórzenia — w wynikach żadne imię nie może się powtórzyć.
Obie funkcje zwracają **posortowaną** listę imion. Jeśli szukanej osoby nie ma w sieci jako klucza,
zgłoś `KeyError` (zrobi to samo odczytanie `network[imię]`), a jeśli `network` nie jest słownikiem — `TypeError`.

2. **`mutual_friends(network, a, b)`** — wspólni znajomi osób `a` i `b`:
   `mutual_friends(network, "Ala", "Darek")` → `["Bartek"]`,
   `mutual_friends(network, "Darek", "Ewa")` → `[]`.
3. **`suggest_friends(network, person)`** — propozycje nowych znajomych: wszyscy znajomi znajomych
   osoby `person`, **oprócz** niej samej i jej obecnych znajomych.
   `suggest_friends(network, "Ala")` → `["Darek"]`,
   `suggest_friends(network, "Darek")` → `["Ala", "Celina"]`,
   `suggest_friends(network, "Bartek")` → `[]`.
   Znajomy, który nie ma własnego wpisu w sieci, to ktoś bez znajomych — nie zgłaszaj dla niego błędu.
