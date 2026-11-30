# Dekoratory

Dekorator to funkcja, która przyjmuje funkcję i zwraca nową — zwykle „opakowanie”, które dokłada
jakieś zachowanie: wypisuje logi, mierzy czas, ponawia próby, zapamiętuje wyniki. Dekoratory łączą
wszystko z tego modułu: funkcje jako obiekty, domknięcia, `*args` i `**kwargs`, a często też wyjątki.

## Dekorator bez magii

```python
def shout(func):
    def wrapper(text):
        return func(text).upper() + "!"
    return wrapper

def greet(name):
    return f"cześć, {name}"

loud_greet = shout(greet)
loud_greet("ala")   # 'CZEŚĆ, ALA!'
greet("ala")        # 'cześć, ala' — oryginał się nie zmienił
```

`shout` dostaje funkcję `greet`, definiuje w środku `wrapper`, który ją wywołuje i przerabia wynik,
i zwraca `wrapper`. To zwykłe domknięcie z lekcji o zasięgu: `wrapper` pamięta `func`.

## Składnia `@` — krok po kroku

Zapis z `@` nad definicją to skrót od „udekoruj i zapisz pod tą samą nazwą”:

```python
@shout
def greet(name):
    return f"cześć, {name}"

# to samo co:
# def greet(name): ...
# greet = shout(greet)

greet("ala")   # 'CZEŚĆ, ALA!'
```

| moment | co się dzieje |
|---|---|
| wykonanie `def greet` z `@shout` (raz) | Python tworzy funkcję `greet`, wywołuje `shout(greet)` i wynik — `wrapper` — zapisuje pod nazwą `greet` |
| `greet("ala")` (przy każdym wywołaniu) | wykonuje się `wrapper("ala")` |
| w środku `wrapper` | `func("ala")` wywołuje **oryginalne** `greet` → `'cześć, ala'` |
| koniec `wrapper` | `'cześć, ala'.upper() + "!"` → `'CZEŚĆ, ALA!'` |

Sam dekorator działa **raz**, przy definicji funkcji; `wrapper` — przy każdym wywołaniu.

## Uniwersalny wrapper: `*args, **kwargs`

`wrapper(text)` pasuje tylko do funkcji z jednym argumentem. Żeby dekorator działał z dowolną funkcją,
wrapper przyjmuje wszystko i wszystko przekazuje dalej:

```python
def log_calls(func):
    def wrapper(*args, **kwargs):
        print(f"wywołuję {func.__name__}{args} {kwargs}")
        result = func(*args, **kwargs)
        print(f"{func.__name__} zwróciło {result!r}")
        # bez tego udekorowana funkcja zwracałaby None
        return result
    return wrapper

@log_calls
def add(a, b=0):
    return a + b

add(2, b=3)
# wypisze: wywołuję add(2,) {'b': 3}
# wypisze: add zwróciło 5
# zwróci: 5
```

## `functools.wraps` — zachowaj tożsamość funkcji

Po udekorowaniu nazwa `greet` wskazuje na `wrapper` — i to widać:

```python
@shout
def greet(name):
    """Zwraca powitanie."""
    return f"cześć, {name}"

greet.__name__   # 'wrapper'
greet.__doc__    # None — docstring zniknął
```

`help(greet)`, komunikaty błędów i raporty testów pokazywałyby teraz `wrapper`. Naprawia to
`functools.wraps(func)` nałożone na wrapper — kopiuje z `func` m.in. `__name__` i `__doc__`,
a w `__wrapped__` zapamiętuje oryginał:

```python
import functools

def log_calls(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"wywołuję {func.__name__}{args} {kwargs}")
        return func(*args, **kwargs)
    return wrapper

@log_calls
def add(a, b=0):
    """Dodaje dwie liczby."""
    return a + b

add.__name__      # 'add'
add.__doc__       # 'Dodaje dwie liczby.'
add.__wrapped__   # <function add at 0x...> — oryginalna funkcja
```

Zasada: każdy wrapper dostaje `@functools.wraps(func)`.

## Stan dekoratora: atrybuty funkcji

Funkcja to obiekt, więc można jej dopisać atrybut — jak zmienną. Dekorator może w ten sposób
udostępnić na zewnątrz to, co zapamiętał:

```python
def memoize(func):
    cache = {}

    @functools.wraps(func)
    def wrapper(n):
        if n not in cache:
            cache[n] = func(n)   # liczymy tylko za pierwszym razem
        return cache[n]

    # atrybut funkcji — można zajrzeć do pamięci
    wrapper.cache = cache
    return wrapper

@memoize
def slow_square(n):
    """Zwraca n do kwadratu (udaje długie liczenie)."""
    return n * n

slow_square(4)      # 16 — policzone
slow_square(4)      # 16 — wzięte z pamięci
slow_square(5)      # 25
slow_square.cache   # {4: 16, 5: 25}
```

Każde użycie `memoize` tworzy osobny słownik `cache` i osobny `wrapper`, więc dwie udekorowane funkcje
nie dzielą pamięci. Gotowy, dopracowany odpowiednik tego dekoratora to `functools.cache`.

## Pomiar czasu

Do mierzenia odcinków czasu służy `time.perf_counter()` — zegar o dużej dokładności, który zawsze idzie
do przodu. Pojedynczy odczyt nic nie znaczy; liczy się różnica dwóch odczytów, w sekundach:

```python
import time

start = time.perf_counter()
sum(range(1_000_000))
elapsed = time.perf_counter() - start
# float, np. 0.012 — zależy od komputera
```

Jeśli pomiar ma się zapisać także wtedy, gdy mierzony kod zgłosi wyjątek, umieść zapis w `finally`
(lekcja o wyjątkach).

## Dekorator z argumentami — krok po kroku

W `@repeat(3)` są nawiasy, więc `repeat(3)` wykonuje się **najpierw**, a funkcję dekoruje dopiero
jego wynik. Potrzebny jest dodatkowy poziom — fabryka dekoratorów:

```python
def repeat(times):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            results = []
            for _ in range(times):
                results.append(func(*args, **kwargs))
            return results
        return wrapper
    return decorator

@repeat(3)
def hello(name):
    return f"hej, {name}"

hello("Ola")   # ['hej, Ola', 'hej, Ola', 'hej, Ola']
```

| krok | wywołanie | wynik |
|---|---|---|
| 1 | `repeat(3)` | funkcja `decorator`, która pamięta `times = 3` |
| 2 | `decorator(hello)` | funkcja `wrapper`, która pamięta `func = hello` i `times = 3` |
| 3 | `hello = wrapper` | od teraz nazwa `hello` wskazuje na `wrapper` |
| 4 | `hello("Ola")` | `wrapper("Ola")` trzy razy wywołuje oryginalne `hello` |

Trzy poziomy, trzy zadania: `repeat` przyjmuje ustawienia, `decorator` — funkcję, a `wrapper` —
argumenty wywołania. Ustawienia warto sprawdzić od razu w `repeat`: błąd poleci przy definicji
funkcji, a nie dopiero przy jej pierwszym wywołaniu.

Klasyczny przykład fabryki to ponawianie prób (*retry*). Połączenia sieciowe czasem zawodzą tylko
na chwilę, więc zamiast od razu się poddawać, próbuje się jeszcze kilka razy — w prawdziwym kodzie
zwykle z krótką przerwą (`time.sleep`) między próbami.

## Kilka dekoratorów naraz

Dekoratory nakładają się od dołu — ten najbliżej funkcji działa pierwszy:

```python
@shout
@log_calls
def greet(name):
    return f"cześć, {name}"

# to samo co: greet = shout(log_calls(greet))
greet("ewa")
# wypisze: wywołuję greet('ewa',) {}
# zwróci: 'CZEŚĆ, EWA!'
```

## Typowe błędy

**Wrapper bez `return`** — wynik oryginalnej funkcji ginie:

```python
def log_calls(func):
    def wrapper(*args, **kwargs):
        print("wywołanie")
        # ❌ udekorowana funkcja zawsze zwraca None
        func(*args, **kwargs)
    return wrapper

def log_calls(func):
    def wrapper(*args, **kwargs):
        print("wywołanie")
        # ✅
        return func(*args, **kwargs)
    return wrapper
```

**Brak `functools.wraps`** — funkcja po udekorowaniu „udaje” wrapper:

```python
# ❌ greet.__name__ == 'wrapper', greet.__doc__ is None
def wrapper(*args, **kwargs):
    ...

# ✅ greet.__name__ == 'greet', docstring zachowany
@functools.wraps(func)
def wrapper(*args, **kwargs):
    ...
```

**Wrapper z parametrami wpisanymi na sztywno** — dekorator działa tylko dla jednej sygnatury:

```python
# ❌ add(2, 3) → TypeError:
#    ... wrapper() takes 1 positional argument but 2 were given
def wrapper(x):
    return func(x)

# ✅ pasuje do każdej funkcji
def wrapper(*args, **kwargs):
    return func(*args, **kwargs)
```

**Fabryka bez nawiasów** — funkcja trafia do parametru z ustawieniami:

```python
# ❌ hello = repeat(hello); hello() → TypeError:
#    ... decorator() missing 1 required positional argument: 'func'
@repeat
def hello():
    return "hej"

# ✅ najpierw repeat(3), potem dekorowanie
@repeat(3)
def hello():
    return "hej"
```

## Zadanie: dekoratory narzędziowe

Napisz dwa dekoratory i jedną fabrykę dekoratorów. Każdy wrapper ma zachować `__name__` i `__doc__`
dekorowanej funkcji (użyj `functools.wraps`), przyjmować dowolne argumenty (`*args, **kwargs`),
przekazywać je dalej i zwracać wynik dekorowanej funkcji.

1. **`count_calls(func)`** — dekorator, który liczy wywołania w atrybucie `calls` udekorowanej funkcji:

   ```python
   @count_calls
   def add(a, b):
       return a + b

   add.calls   # 0
   add(2, 3)   # 5
   add.calls   # 1
   ```

   - liczy także wywołania zakończone wyjątkiem (sam wyjątek leci dalej),
   - każda udekorowana funkcja ma własny licznik,
   - `func`, który nie jest funkcją (np. `5`, `None`, napis) → `TypeError`.
2. **`timed(func)`** — dekorator, który po każdym wywołaniu zapisuje w atrybucie `last_duration` czas
   jego trwania w sekundach (`float` z różnicy dwóch odczytów `time.perf_counter()`):
   - przed pierwszym wywołaniem `last_duration` to `None`,
   - czas zapisuje się także wtedy, gdy funkcja zgłosi wyjątek — a wyjątek leci dalej,
   - `func`, który nie jest funkcją → `TypeError`.
3. **`retry(times=3, exceptions=(Exception,))`** — fabryka dekoratorów, używana z nawiasami:
   `@retry(times=5, exceptions=(ConnectionError,))`. Udekorowana funkcja:
   - wywołuje oryginał i, jeśli się uda, od razu zwraca jego wynik,
   - jeśli oryginał zgłosi wyjątek pasujący do `exceptions` (jeden typ albo krotka typów, dokładnie
     jak w `except` — pasują więc też podklasy), próbuje ponownie, łącznie najwyżej `times` razy,
     za każdym razem z tymi samymi argumentami,
   - po ostatniej nieudanej próbie zgłasza **ostatni** wyjątek, ten z ostatniej próby,
   - wyjątek, który **nie** pasuje do `exceptions`, leci od razu, bez ponawiania.

   Argumenty sprawdź od razu w samym `retry(...)`: `times`, które nie jest typu `int` (np. `"3"`,
   `2.5`, `True`, `None`) → `TypeError`; `times < 1` → `ValueError`. Dzięki temu także pomyłka
   `@retry` bez nawiasów, czyli `retry(func)`, kończy się `TypeError`.
