# Pętle for i while

## `for` i `range`

Pętla `for` przechodzi po kolejnych elementach. Liczby wygeneruje dla niej `range()`:

```python
for i in range(3):            # 0, 1, 2
    print(i)

for i in range(1, 10, 3):     # 1, 4, 7 — start, stop (bez niego), krok
    print(i)
```

`range` nigdy nie zawiera wartości `stop` — to najczęstsze źródło pomyłek „o jeden”:

| zapis | liczby |
|---|---|
| `range(5)` | 0, 1, 2, 3, 4 |
| `range(1, 5)` | 1, 2, 3, 4 |
| `range(1, n + 1)` | 1, 2, …, n |
| `range(10, 0, -2)` | 10, 8, 6, 4, 2 |

## Listy w pigułce

Lista to uporządkowany ciąg wartości (cały moduł 02 jest o strukturach danych):

```python
numbers = [3, 1, 4]
numbers.append(1)     # [3, 1, 4, 1] — dopisanie na końcu
len(numbers)          # 4
numbers[0]            # 3 — indeksy liczymy od zera
numbers[-1]           # 1 — ostatni element
empty = []            # pusta lista

for number in numbers:
    print(number)

for index, number in enumerate(numbers):   # numer elementu i wartość naraz
    print(index, number)
```

## Akumulator — krok po kroku

Najczęstszy wzorzec z pętlami: zmienna utworzona **przed** pętlą i aktualizowana w każdym obrocie.

```python
total = 0
for number in [3, 1, 4]:
    total += number     # skrót od total = total + number
```

Tak zmienia się `total`:

| obrót | `number` | `total` po obrocie |
|---|---|---|
| 1 | 3 | 0 + 3 = 3 |
| 2 | 1 | 3 + 1 = 4 |
| 3 | 4 | 4 + 4 = 8 |

Tak samo zliczasz (`count += 1`), szukasz maksimum albo budujesz listę wyników (`result.append(...)`).
Dla pustej listy pętla nie wykona się ani razu — wynik to wartość startowa, więc wybierz ją tak,
żeby miała sens (np. `0` dla sumy).

## Porównywanie z poprzednim elementem

Czasem trzeba patrzeć na dwa sąsiednie elementy naraz. Wtedy przydaje się indeks:

```python
values = [3, 5, 4, 6, 8]
increases = 0
for i in range(1, len(values)):      # od 1, bo element 0 nie ma poprzednika
    if values[i] > values[i - 1]:
        increases += 1
# increases == 3 (5 > 3, 6 > 4, 8 > 6)
```

## `while` — krok po kroku

`while` powtarza blok, dopóki warunek jest prawdziwy. Upewnij się, że kiedyś przestanie
być — inaczej pętla nigdy się nie skończy (tutaj testy przerwą ją po 10 sekundach
i pokażą, który test się zawiesił):

```python
n = 1234
digits = 0
while n > 0:
    n //= 10        # obcinamy ostatnią cyfrę
    digits += 1
```

| sprawdzenie `n > 0` | `n` po obrocie | `digits` |
|---|---|---|
| 1234 > 0 → tak | 123 | 1 |
| 123 > 0 → tak | 12 | 2 |
| 12 > 0 → tak | 1 | 3 |
| 1 > 0 → tak | 0 | 4 |
| 0 > 0 → **nie, koniec** | | |

Każdy obrót **musi** przybliżać pętlę do końca — tu robi to `n //= 10`.

## `break` i `continue`

`break` natychmiast kończy pętlę, a `continue` przeskakuje do następnego obrotu:

```python
for number in [5, -1, 8, 0, 3]:
    if number < 0:
        continue    # pomiń liczby ujemne
    if number == 0:
        break       # zero kończy przetwarzanie
    print(number)   # wypisze 5 i 8
```

## Typowe błędy

**Pomyłka „o jeden” w `range`** — `range(n)` zaczyna od 0, a `range(1, n)` kończy się na `n - 1`:

```python
for i in range(1, 5):      # ❌ 1, 2, 3, 4 — brakuje 5
    ...
for i in range(1, 5 + 1):  # ✅ 1, 2, 3, 4, 5
    ...
```

**Nieskończona pętla `while`** — zapomniana aktualizacja zmiennej z warunku:

```python
n = 10
while n > 0:
    print(n)        # ❌ n się nie zmienia — pętla kręci się w nieskończoność
    n -= 1          # ✅ każdy obrót zbliża do końca
```

**`return` wewnątrz pętli** — funkcja kończy się już w pierwszym obrocie:

```python
def total(numbers):
    result = 0
    for n in numbers:
        result += n
        return result    # ❌ wcięty w pętli
    return result        # ✅ po pętli
```

**Akumulator zerowany w pętli** — `result = 0` musi stać **przed** `for`, inaczej każdy obrót zaczyna od zera.

**Wynik aktualizowany tylko „przy zmianie”** — jeśli zapisujesz najlepszy wynik dopiero wtedy,
gdy coś się kończy, ostatni fragment danych nie zostanie sprawdzony. Aktualizuj wynik w każdym
obrocie albo dodatkowo po pętli.

## Zadanie

Napisz cztery funkcje — każda wymaga pętli.

1. **`sum_of_digits(n)`** — suma cyfr liczby całkowitej: `1234` → `10`, `0` → `0`.
   Dla liczby ujemnej policz cyfry jej wartości bezwzględnej: `-56` → `11`.
   Coś innego niż `int` (np. `12.5` albo `"12"`) → `TypeError`.
2. **`fizzbuzz(n)`** — lista napisów dla liczb od 1 do `n`: wielokrotności 3 → `"Fizz"`,
   wielokrotności 5 → `"Buzz"`, wielokrotności 15 → `"FizzBuzz"`, pozostałe liczby → liczba jako napis.
   `fizzbuzz(5)` → `["1", "2", "Fizz", "4", "Buzz"]`, `fizzbuzz(0)` → `[]`.
   Ujemne `n` → `ValueError`; coś innego niż `int` → `TypeError`.
3. **`collatz_steps(n)`** — liczba kroków potrzebnych, żeby dojść do 1, jeśli w każdym kroku
   liczbę parzystą dzielisz przez 2, a nieparzystą mnożysz przez 3 i dodajesz 1.
   `collatz_steps(1)` → `0`, `collatz_steps(6)` → `8` (6 → 3 → 10 → 5 → 16 → 8 → 4 → 2 → 1).
   `n` mniejsze niż 1 → `ValueError` (sprawdź to przed pętlą — inaczej `0` zapętli się na zawsze);
   coś innego niż `int` → `TypeError`.
4. **`longest_streak(items)`** — długość najdłuższej serii **sąsiadujących** równych elementów listy:
   `[1, 1, 2, 2, 2, 1]` → `3`, `["a", "b"]` → `1`, `[]` → `0`.
   `None` zamiast listy → `TypeError` (Python zgłosi go sam, gdy spróbujesz po nim iterować).
