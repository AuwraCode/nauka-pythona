# Zasięg zmiennych i domknięcia

Każda zmienna ma swój **zasięg** — obszar kodu, w którym jej nazwa coś znaczy. Ta lekcja wyjaśnia,
skąd funkcja bierze wartości zmiennych, dlaczego niewinne `counter += 1` potrafi zgłosić błąd
i jak funkcja może „pamiętać” dane między wywołaniami.

## Zmienne lokalne i globalne

```python
discount = 0.1   # zmienna globalna — zdefiniowana na poziomie pliku

def final_price(price):
    total = price * (1 - discount)   # odczyt zmiennej globalnej działa
    return total

final_price(200)   # 180.0
total              # NameError: name 'total' is not defined
```

`price` i `total` to zmienne **lokalne**: powstają przy każdym wywołaniu i znikają po `return`, więc
poza funkcją ich nie ma. `discount` jest **globalna** — widać ją w całym pliku, także w funkcjach.

## Gdzie Python szuka nazwy: LEGB

Gdy funkcja używa jakiejś nazwy, Python szuka jej kolejno w czterech miejscach i bierze pierwsze trafienie:

| kolejność | zasięg | co tam jest |
|---|---|---|
| L — *Local* | bieżąca funkcja | parametry i zmienne przypisane w tej funkcji |
| E — *Enclosing* | funkcje zewnętrzne | zmienne funkcji, wewnątrz której zdefiniowano bieżącą |
| G — *Global* | plik (moduł) | zmienne i funkcje z najwyższego poziomu pliku |
| B — *Built-in* | wbudowane | `len`, `print`, `sum`, `max`… |

```python
x = "globalna"

def outer():
    x = "zewnętrzna"
    def inner():
        return x        # L: brak, E: jest → "zewnętrzna"
    return inner()

outer()   # 'zewnętrzna'
```

## Przypisanie tworzy zmienną lokalną — krok po kroku

Odczyt zmiennej globalnej w funkcji działa, ale przypisanie do niej — już nie:

```python
counter = 0

def increment():
    counter += 1
    return counter

increment()
# UnboundLocalError: cannot access local variable 'counter'
#                    where it is not associated with a value
```

1. Czytając `def`, Python widzi przypisanie `counter += 1` i uznaje, że `counter` jest **lokalna** —
   w całej funkcji, od pierwszej linii.
2. Przy wywołaniu `counter += 1` znaczy `counter = counter + 1`, więc najpierw trzeba odczytać prawą stronę.
3. Lokalna `counter` nie ma jeszcze wartości. Globalnej Python już nie szuka — nazwa została uznana
   za lokalną. Stąd błąd.

## `global` — i dlaczego go unikać

Słowo `global` mówi: „ta nazwa w tej funkcji oznacza zmienną globalną”:

```python
counter = 0

def increment():
    global counter
    counter += 1
    return counter

increment()   # 1
increment()   # 2
```

To działa, ale wynik zależy od tego, co wydarzyło się wcześniej w programie, a każda funkcja może
zmienić `counter` bez ostrzeżenia. Takie funkcje trudno testować — wynik jednego testu zależy od innych.
Zwykle lepiej przekazać dane parametrem i oddać wynik przez `return` albo użyć domknięcia.

## Funkcja w funkcji

Funkcję można zdefiniować wewnątrz innej funkcji i zwrócić ją jak każdą wartość — **bez nawiasów**:

```python
def make_greeting(greeting):
    def greet(name):
        # greeting pochodzi z funkcji zewnętrznej (E w LEGB)
        return f"{greeting}, {name}!"
    return greet

hello = make_greeting("Cześć")
hello("Ala")   # 'Cześć, Ala!'
```

`hello` to teraz funkcja `greet` — wywołanie `hello("Ala")` wykonuje jej ciało.

## Domknięcia — krok po kroku

Wewnętrzna funkcja **pamięta** zmienne funkcji zewnętrznej, nawet gdy ta dawno się skończyła.
Funkcja razem z zapamiętanymi zmiennymi to **domknięcie** (*closure*):

```python
def make_multiplier(factor):
    def multiply(x):
        return x * factor
    return multiply

double = make_multiplier(2)
triple = make_multiplier(3)
double(5)    # 10
triple(5)    # 15
```

| krok | co się dzieje |
|---|---|
| `make_multiplier(2)` | powstaje `factor = 2` i funkcja `multiply`, która go używa; `make_multiplier` się kończy, ale `factor` nie znika — trzyma go `multiply` |
| `make_multiplier(3)` | **nowe** wywołanie: nowe `factor = 3` i nowa funkcja `multiply` |
| `double(5)` | `x = 5`, `factor` z domknięcia to `2` → `10` |
| `triple(5)` | `x = 5`, `factor` z domknięcia to `3` → `15` |

Każde wywołanie fabryki tworzy osobny komplet zmiennych, więc `double` i `triple` sobie nie przeszkadzają.

## `nonlocal` — zmiana zmiennej funkcji zewnętrznej

Odczyt zmiennej z domknięcia działa od razu, ale do przypisania potrzebne jest `nonlocal` —
z tego samego powodu co `global` wyżej:

```python
def make_piggy_bank():
    total = 0
    def deposit(amount):
        nonlocal total     # bez tego: UnboundLocalError
        total += amount
        return total
    return deposit

bank = make_piggy_bank()
bank(10)    # 10
bank(5)     # 15
other = make_piggy_bank()
other(1)    # 1 — osobna skarbonka z własnym total
```

| wywołanie | `total` przed | `total` po | wynik |
|---|---|---|---|
| `bank(10)` | `0` | `10` | `10` |
| `bank(5)` | `10` | `15` | `15` |
| `other(1)` | `0` (własne!) | `1` | `1` |

`nonlocal` jest potrzebne tylko przy **przypisaniu** nazwy (`=`, `+=`). Metoda, która zmienia obiekt —
np. `append` na liście — niczego nie przypisuje, więc działa bez niego:

```python
def make_logger():
    messages = []
    def log(text):
        # zmiana listy, a nie przypisanie — nonlocal niepotrzebny
        messages.append(text)
        return len(messages)
    return log

log = make_logger()
log("start")    # 1
log("koniec")   # 2
```

Typ funkcji zapisuje się w adnotacji jako `Callable[[argumenty], wynik]` (import:
`from collections.abc import Callable`). `make_piggy_bank` zwraca więc `Callable[[float], float]` —
„funkcję, która przyjmuje float i zwraca float”. Więcej o funkcjach jako wartościach w następnej lekcji.

## Pułapka: domknięcie w pętli — krok po kroku

Domknięcie pamięta **zmienną**, a nie jej wartość z chwili, w której powstała funkcja:

```python
def make_adders():
    adders = []
    for n in range(3):
        def add(x):
            return x + n
        adders.append(add)
    return adders

[f(10) for f in make_adders()]   # [12, 12, 12] — a nie [10, 11, 12]!
```

1. Pętla trzy razy tworzy funkcję `add`. Wszystkie trzy korzystają z **tej samej** zmiennej `n`.
2. Gdy pętla się kończy, `n` ma wartość `2`.
3. Funkcje są wywoływane dopiero potem — każda odczytuje `n` w tej chwili, czyli `2`.

Naprawa: daj każdej funkcji własną zmienną. Najczytelniej przez fabrykę, która przy każdym wywołaniu
tworzy nowe `n`:

```python
def make_adder(n):
    def add(x):
        return x + n
    return add

adders = [make_adder(n) for n in range(3)]
[f(10) for f in adders]   # [10, 11, 12]
```

Drugi sposób to wartość domyślna: `def add(x, n=n):`. Jest liczona w chwili wykonania `def`,
czyli osobno w każdym obrocie pętli.

## Typowe błędy

**Przypisanie bez `nonlocal`** — wewnętrzna funkcja uznaje zmienną za swoją, lokalną:

```python
def make_sentence():
    text = ""
    def add_word(word):
        # ❌ UnboundLocalError: cannot access local variable 'text' ...
        text += " " + word
        return text.strip()
    return add_word

def make_sentence():
    text = ""
    def add_word(word):
        # ✅ text z funkcji zewnętrznej
        nonlocal text
        text += " " + word
        return text.strip()
    return add_word
```

**Zwrócenie wyniku zamiast funkcji** — nawiasy wywołują funkcję od razu:

```python
def make_greeting(greeting):
    def greet(name):
        return f"{greeting}, {name}!"
    # ❌ TypeError:
    #    ... greet() missing 1 required positional argument: 'name'
    return greet()
    # ✅ zwracasz funkcję — wywoła ją ktoś inny
    return greet
```

**Nazwa wbudowana jako zmienna** — przykrywa funkcję z poziomu B w LEGB:

```python
sum = 0
for price in [5, 10]:
    sum += price
sum([1, 2])    # ❌ TypeError: 'int' object is not callable

total = 0      # ✅ własna nazwa — sum zostaje funkcją
```

**`global` zamiast parametrów** — wynik zależy od historii programu, a nie od argumentów:

```python
balance = 0

# ❌ każde wywołanie po cichu zmienia globalne saldo
def add_income(amount):
    global balance
    balance += amount
    return balance

# ✅ wszystko, czego funkcja potrzebuje, dostaje w argumentach
def add_income(balance, amount):
    return balance + amount
```

## Zadanie: liczniki, średnie i historia

Napisz cztery **fabryki funkcji** — każda zwraca funkcję (albo dwie) zdefiniowaną w środku. Stan trzymaj
w domknięciach: bez zmiennych globalnych i bez `global`.

1. **`make_counter(start=0, step=1)`** — zwraca funkcję `counter()` bez parametrów. Każde wywołanie
   zwiększa wartość o `step` i zwraca nową wartość: dla `c = make_counter(10, 5)` kolejne `c()` zwracają
   `15`, `20`, `25`. Bez argumentów: `1`, `2`, `3`…; `step` może być ujemny (`make_counter(step=-1)` →
   `-1`, `-2`…). Każdy licznik liczy osobno.
   `start` albo `step`, które nie są typu `int` (np. `"1"`, `1.5`, `None`, `True`) → `TypeError`;
   `step == 0` → `ValueError`. Błędy zgłaszaj **już w `make_counter`**, a nie dopiero przy wywołaniu licznika.
2. **`make_running_average()`** — zwraca funkcję `add(value)`, która dopisuje pomiar i zwraca średnią
   **wszystkich** dotychczasowych pomiarów: `add(10)` → `10.0`, `add(20)` → `15.0`, `add(60)` → `30.0`.
   `value`, który nie jest liczbą (`int` albo `float`, ale nie `bool`) → `TypeError`, a stan zostaje
   bez zmian — kolejne poprawne wywołanie liczy tak, jakby złego nie było. Każda funkcja z osobnego
   wywołania `make_running_average()` ma własne pomiary.
3. **`make_multipliers(n)`** — zwraca listę `n` funkcji; funkcja o indeksie `i` mnoży swój argument
   przez `i`: `[f(10) for f in make_multipliers(4)]` → `[0, 10, 20, 30]`, a `make_multipliers(0)` → `[]`.
   Ujemne `n` → `ValueError`; `n`, które nie jest typu `int` (np. `2.0`, `"3"`, `None`, `True`) → `TypeError`.
4. **`make_history(limit)`** — zwraca krotkę dwóch funkcji `(add, get)` ze **wspólną** historią:
   - `add(item)` dopisuje element na koniec i niczego nie zwraca; gdy elementów jest więcej niż `limit`,
     najstarszy wypada,
   - `get()` zwraca listę zapamiętanych elementów od najstarszego — jako **kopię**, więc zmiana zwróconej
     listy nie zmienia historii.

   Przykład: `add, get = make_history(3)`, potem `add("a")`, `add("b")`, `add("c")`, `add("d")` →
   `get()` zwraca `["b", "c", "d"]`. Każda historia jest osobna.
   `limit` mniejszy niż 1 → `ValueError`; `limit`, który nie jest typu `int` (np. `"3"`, `None`, `2.5`,
   `True`) → `TypeError`.
