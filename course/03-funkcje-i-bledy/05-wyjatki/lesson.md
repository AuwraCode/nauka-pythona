# Wyjątki: try, except, else, finally

Gdy coś pójdzie nie tak — dzielenie przez zero, brak klucza w słowniku, tekst zamiast liczby —
Python **zgłasza wyjątek**: przerywa normalne wykonanie i szuka kogoś, kto błąd obsłuży.
Do tej pory wyjątki były w zadaniach tylko zgłaszane przez `raise`; teraz nauczysz się je łapać.

## Traceback — jak czytać komunikat o błędzie

Jeśli nikt nie złapie wyjątku, program kończy się **tracebackiem**:

```python
def average(numbers):
    return sum(numbers) / len(numbers)

def report(numbers):
    return f"średnia: {average(numbers):.2f}"

report([])
```

```
Traceback (most recent call last):
  File "report.py", line 7, in <module>
    report([])
  File "report.py", line 5, in report
    return f"średnia: {average(numbers):.2f}"
  File "report.py", line 2, in average
    return sum(numbers) / len(numbers)
ZeroDivisionError: division by zero
```

Czytaj od dołu. Ostatnia linia mówi, **co** się stało: typ wyjątku i komunikat. Wyżej jest droga,
którą przeszedł program: kto kogo wywołał. Najgłębsze wywołanie — miejsce, w którym błąd powstał —
stoi tuż nad komunikatem.

## `try` i `except`

Kod, który może zgłosić wyjątek, wstawiasz do bloku `try`, a jego obsługę — do `except`:

```python
def average(numbers):
    try:
        return sum(numbers) / len(numbers)
    except ZeroDivisionError:
        return 0.0

average([2, 4])   # 3.0
average([])       # 0.0
```

1. Python wykonuje blok `try`.
2. Jeśli nic się nie stało, blok `except` jest pomijany.
3. Jeśli w którejś linii poleci wyjątek, **reszta bloku `try` jest pomijana**, a Python szuka `except`
   z pasującym typem. Wykonuje pierwszy pasujący.
4. Jeśli żaden `except` nie pasuje, wyjątek leci dalej — do funkcji, która wywołała bieżącą.

## Łap konkretne wyjątki

Najczęstsze wbudowane wyjątki:

| wyjątek | kiedy | przykład |
|---|---|---|
| `ValueError` | dobry typ, zła wartość | `int("abc")` |
| `TypeError` | zły typ | `"2" + 2`, `int(None)` |
| `KeyError` | brak klucza w słowniku | `{"a": 1}["b"]` |
| `IndexError` | indeks poza listą | `[1, 2][5]` |
| `ZeroDivisionError` | dzielenie przez zero | `1 / 0` |
| `AttributeError` | brak atrybutu albo metody | `None.upper()` |

Łap tylko to, czego się spodziewasz i co umiesz sensownie obsłużyć. Bloków `except` może być kilka,
a jeden może łapać kilka typów naraz — wtedy podajesz je w krotce. `as error` daje dostęp do obiektu
wyjątku, a `str(error)` — do jego komunikatu:

```python
def read_setting(settings, name):
    try:
        value = settings[name]
        return int(value)
    except KeyError:
        return "brak ustawienia"
    except (ValueError, TypeError) as error:
        return f"zła wartość: {error}"

settings = {"port": "8080", "debug": "tak", "timeout": None}
read_setting(settings, "port")
# 8080
read_setting(settings, "host")
# 'brak ustawienia'
read_setting(settings, "debug")
# "zła wartość: invalid literal for int() with base 10: 'tak'"
read_setting(settings, "timeout")
# "zła wartość: int() argument must be a string, ... not 'NoneType'"
```

## `else` i `finally` — krok po kroku

`try` ma jeszcze dwa opcjonalne bloki:

- `else` wykonuje się **tylko wtedy, gdy w `try` nie było wyjątku**. To miejsce na kod „dalszy ciąg
  po sukcesie” — jego błędy nie zostaną przez pomyłkę złapane przez `except` wyżej.
- `finally` wykonuje się **zawsze**: po sukcesie, po obsłużonym błędzie, po błędzie, którego nikt nie
  złapał, a nawet po `return`. To miejsce na sprzątanie (zamknięcie pliku, połączenia).

```python
def load_number(text):
    print("start")
    try:
        number = int(text)
    except ValueError:
        print("błąd")
    else:
        print("sukces")
    finally:
        print("sprzątanie")
```

| wywołanie | co się dzieje w `try` | wypisze |
|---|---|---|
| `load_number("12")` | bez wyjątku | start, sukces, sprzątanie |
| `load_number("x")` | `ValueError` — złapany | start, błąd, sprzątanie |
| `load_number(None)` | `TypeError` — nikt go nie łapie | start, sprzątanie — i `TypeError` leci dalej |

`finally` działa nawet wtedy, gdy funkcja już „wychodzi” przez `return`:

```python
def check():
    try:
        return "z try"
    finally:
        print("finally i tak się wykona")

check()
# najpierw wypisze "finally i tak się wykona", potem zwróci 'z try'
```

## Jak wyjątek wędruje przez wywołania — krok po kroku

```python
def parse_price(text):
    return float(text)

def total_price(texts):
    total = 0
    for text in texts:
        total += parse_price(text)
    return total

def checkout(texts):
    try:
        return f"Do zapłaty: {total_price(texts):.2f} zł"
    except ValueError:
        return "Niepoprawna cena w koszyku"

checkout(["4.50", "3"])     # 'Do zapłaty: 7.50 zł'
checkout(["4.50", "abc"])   # 'Niepoprawna cena w koszyku'
```

Tak przebiega `checkout(["4.50", "abc"])`:

| funkcja | ma `try`? | co się dzieje |
|---|---|---|
| `parse_price("4.50")` | nie | zwraca `4.5` |
| `parse_price("abc")` | nie | `float("abc")` zgłasza `ValueError` — funkcja natychmiast się kończy |
| `total_price` | nie | pętla zostaje przerwana, `return total` się nie wykona — wyjątek leci wyżej |
| `checkout` | tak, `except ValueError` | łapie wyjątek i zwraca komunikat |

Wyjątek „wypływa” przez kolejne wywołania, aż trafi na pasujący `except`. Dzięki temu obsługę błędu
możesz umieścić tam, gdzie wiadomo, co z nim zrobić — niekoniecznie tam, gdzie powstał.

## Hierarchia wyjątków

Wyjątki tworzą drzewo — `except` łapie wskazany typ i wszystkie jego „podtypy”:

```
Exception
├── ArithmeticError
│   └── ZeroDivisionError
├── LookupError
│   ├── IndexError
│   └── KeyError
├── TypeError
└── ValueError
```

`except LookupError:` złapie i `KeyError`, i `IndexError`, a `except Exception:` — prawie wszystko.
Bloki `except` są sprawdzane od góry, więc szczegółowe typy stawiaj przed ogólnymi.

## Samo `raise` — obsłuż i przekaż dalej

Czasem chcesz zareagować na błąd (np. coś zapisać), ale nie ukrywać go przed wywołującym.
Samo `raise` w bloku `except` zgłasza ponownie ten sam wyjątek:

```python
def load_age(data):
    try:
        return int(data["age"])
    except (KeyError, ValueError):
        print(f"nie udało się odczytać wieku z {data!r}")
        raise

load_age({"age": "dużo"})
# wypisze: nie udało się odczytać wieku z {'age': 'dużo'}
# i zgłosi: ValueError: invalid literal for int() with base 10: 'dużo'
```

## Dwa style: sprawdź albo spróbuj

```python
# „Sprawdź, zanim zrobisz” (LBYL — look before you leap)
if "email" in user:
    email = user["email"]
else:
    email = None

# „Zrób i obsłuż błąd”
# (EAFP — easier to ask forgiveness than permission)
try:
    email = user["email"]
except KeyError:
    email = None
```

Dla jednego klucza najprościej użyć `user.get("email")`. Styl EAFP pokazuje siłę tam, gdzie po drodze
może się nie udać wiele rzeczy naraz — np. w zagnieżdżonych danych, gdzie na każdym poziomie może
brakować klucza albo stać wartość złego typu. Zamiast stosu `if`-ów wystarczy jeden `try`.

## Typowe błędy

**Łapanie wszystkiego** — `except Exception:` (albo samo `except:`) połyka także błędy w Twoim kodzie:

```python
VAT = 0.23

def gross(price):
    try:
        return price * (1 + vat)   # literówka: vat zamiast VAT
    # ❌ NameError połknięty — funkcja zawsze zwraca None
    except Exception:
        return None

def gross(price):
    try:
        return price * (1 + VAT)
    # ✅ tylko błąd, którego się spodziewasz; literówka od razu by wyszła
    except TypeError:
        return None
```

**Za dużo kodu w `try`** — błąd z innej linii zostanie wzięty za ten, który obsługujesz:

```python
try:
    number = int(text)
    # ❌ ValueError z save() też trafi do except — „to nie liczba”?
    save(number)
except ValueError:
    print("to nie liczba")

try:
    number = int(text)
except ValueError:
    print("to nie liczba")
else:
    # ✅ w try zostaje tylko linia, której błąd umiesz obsłużyć
    save(number)
```

**Ogólny wyjątek przed szczegółowym** — dalsze bloki nigdy się nie wykonają:

```python
try:
    value = data[key]
except LookupError:  # ❌ łapie też KeyError, więc blok niżej jest martwy
    value = None
except KeyError:
    value = "brak klucza"
```

✅ Najpierw `except KeyError:`, dopiero potem `except LookupError:`.

**Kilka typów z `as`, ale bez nawiasów:**

```python
# ❌ SyntaxError:
#    multiple exception types must be parenthesized when using 'as'
except ValueError, TypeError as error:
# ✅
except (ValueError, TypeError) as error:
```

**`return` w `finally`** — połyka wyjątek, który właśnie leciał (Python 3.14 ostrzega wtedy
`SyntaxWarning: 'return' in a 'finally' block`):

```python
def risky():
    try:
        return 1 / 0
    finally:
        # ❌ ZeroDivisionError znika bez śladu, funkcja zwraca 'ok'
        return "ok"
```

✅ W `finally` tylko sprzątaj, a wynik zwracaj w `try`, `except` albo `else`.

## Zadanie: bezpieczne operacje

Napisz cztery funkcje. W każdej łap **tylko** wymienione wyjątki — pozostałe mają lecieć dalej.

1. **`safe_divide(a, b)`** — zwraca `a / b`, a gdy `b` jest zerem (także `0.0`) — `None`.
   `safe_divide(10, 4)` → `2.5`, `safe_divide(5, 0)` → `None`. Złap tylko `ZeroDivisionError`:
   dla złych typów (`safe_divide("10", 2)`, `safe_divide(10, None)`) `TypeError` zgłoszony przez Pythona
   ma polecieć dalej.
2. **`sum_valid(values)`** — `values` to lista napisów. Zamień każdy napis na liczbę przez `int()`
   (spacje na brzegach `int` pomija sam) i zwróć krotkę `(suma poprawnych liczb, lista odrzuconych napisów)`.
   Odrzucony jest napis, dla którego `int()` zgłasza `ValueError` — np. `"abc"`, `""` albo `"4.5"`.
   Odrzucone napisy zachowaj w oryginalnej postaci i kolejności:
   `sum_valid(["10", " 5 ", "abc", "-3", "", "4.5"])` → `(12, ["abc", "", "4.5"])`, `sum_valid([])` → `(0, [])`.
   `None` zamiast listy albo `None` (lub lista) jako element → `TypeError` — tego wyjątku nie łap.
3. **`safe_get(data, *path, default=None)`** — idzie po zagnieżdżonych słownikach i listach kolejnymi
   kluczami albo indeksami z `path` i zwraca to, co znajdzie na końcu:
   `safe_get({"user": {"langs": ["python", "sql"]}}, "user", "langs", 1)` → `"sql"`.
   Pusta ścieżka zwraca całe `data`, a ujemne indeksy działają jak zwykle. Jeśli po drodze brakuje klucza
   (`KeyError`), indeks wychodzi poza listę (`IndexError`) albo wartości nie da się indeksować tym kluczem
   (`TypeError` — np. `None`, `True`, napis indeksowany napisem, lista jako klucz), zwróć `default`.
   `None` zapisane w danych to zwykła wartość: `safe_get({"a": None}, "a", default=5)` → `None`.
4. **`run_logged(func, log)`** — wywołuje `func()` bez argumentów i dopisuje przebieg na koniec listy `log`:
   - zawsze najpierw `"start"`, a na samym końcu `"koniec"` — także wtedy, gdy wyjątek leci dalej,
   - po sukcesie, przed `"koniec"`: `"sukces"`; funkcja zwraca wynik `func()` (również gdy jest nim `None`),
   - po `ValueError`: wpis `"błąd: <komunikat wyjątku>"`, np. `"błąd: zła wartość"`; funkcja zwraca `None`,
   - każdy inny wyjątek (np. `ZeroDivisionError`, `KeyError`) leci dalej, a w logu zostaje
     `["start", "koniec"]`,
   - `func`, które nie jest funkcją (np. `5`, `None`) → `TypeError` jeszcze przed wpisem `"start"` —
     log zostaje pusty.

   Wpisy już obecne w `log` zostają na swoim miejscu.
