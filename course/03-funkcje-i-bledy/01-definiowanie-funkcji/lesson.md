# Definiowanie funkcji

Funkcja to nazwany kawałek kodu: piszesz go raz, a potem wywołujesz, ile razy chcesz — za każdym razem
z innymi danymi. W module 01 funkcje były gotowym wzorcem do naśladowania; teraz poznasz je od środka.

```python
def price_with_vat(net, vat_rate):
    gross = net * (1 + vat_rate)
    return round(gross, 2)

price_with_vat(100, 0.23)   # 123.0
price_with_vat(50, 0.08)    # 54.0
```

- `def` zaczyna definicję. Po nim stoi nazwa (`snake_case`) i w nawiasach **parametry** — nazwy,
  pod którymi funkcja dostanie dane wejściowe.
- Ciało funkcji to wcięty blok pod dwukropkiem.
- `return` oddaje wynik temu, kto wywołał funkcję.
- Wartości podane przy wywołaniu (`100`, `0.23`) to **argumenty**.

## Co się dzieje przy wywołaniu — krok po kroku

```python
total = price_with_vat(100, 0.23) + 5
```

1. Python oblicza argumenty: `100` i `0.23`.
2. Tworzy parametry jako nowe zmienne: `net = 100`, `vat_rate = 0.23`. Istnieją tylko na czas
   tego jednego wywołania.
3. Wykonuje ciało: `gross` to `123.0`, a `return round(gross, 2)` oddaje `123.0` i **kończy funkcję**.
4. Wywołanie zostaje w wyrażeniu zastąpione wynikiem: `total = 123.0 + 5`, czyli `128.0`.

Funkcja nie wie, skąd przyszły wartości — dostaje tylko je same. Argumentem może więc być liczba,
zmienna albo wynik innego wywołania: `price_with_vat(price, rate)`, `price_with_vat(abs(x), 0.23)`.

## Funkcja wywołuje funkcję

Większe zadanie dzielisz na małe funkcje i składasz je jak klocki:

```python
def square(x):
    return x * x

def sum_of_squares(a, b):
    return square(a) + square(b)

sum_of_squares(3, 4)   # 25
```

Tak przebiega wywołanie `sum_of_squares(3, 4)`:

| krok | wywołanie | zmienne tego wywołania | co się dzieje |
|---|---|---|---|
| 1 | `sum_of_squares(3, 4)` | `a = 3`, `b = 4` | potrzebuje `square(a)`, więc czeka |
| 2 | `square(3)` | `x = 3` | zwraca `9` |
| 3 | `square(4)` | `x = 4` | zwraca `16` |
| 4 | `sum_of_squares(3, 4)` | `a = 3`, `b = 4` | liczy `9 + 16` i zwraca `25` |

Każde wywołanie ma **własne** zmienne: `x` z kroku 2 i `x` z kroku 3 to dwie różne zmienne, które
znikają po `return`. Dokładniej o tym, gdzie „żyją” zmienne, mówi lekcja o zasięgu.

## `return` od środka

- `return` kończy funkcję natychmiast — kod pod nim się nie wykona.
- Funkcja może mieć kilka instrukcji `return`, np. wczesny `return` dla przypadków szczególnych.
- Funkcja bez `return` (albo z samym `return`, bez wartości) zwraca `None`.
- Kilka wartości po przecinku to **jedna krotka** — wywołujący może ją od razu rozpakować:

```python
def divide_with_remainder(a, b):
    return a // b, a % b

divide_with_remainder(17, 5)
# (3, 2)
quotient, rest = divide_with_remainder(17, 5)
# quotient == 3, rest == 2
```

## Docstringi

Docstring to napis w potrójnym cudzysłowie, który jest **pierwszą instrukcją** w ciele funkcji.
Opisuje, co funkcja robi, i jest dostępny z poziomu programu:

```python
def bmi(weight, height):
    """Zwraca BMI: masa (kg) podzielona przez kwadrat wzrostu (m).

    bmi(70, 1.75) -> 22.857142857142858
    """
    return weight / height ** 2

bmi.__doc__
# 'Zwraca BMI: masa (kg) podzielona przez kwadrat wzrostu (m).\n\n...'
help(bmi)
# wypisuje nagłówek funkcji i jej docstring
```

Konwencja: pierwsza linia to krótkie podsumowanie („Zwraca…”), a po pustej linii szczegóły i przykład.
Edytor pokazuje docstring po najechaniu kursorem na nazwę funkcji. Docstring mówi, **co** funkcja robi
(dla tych, którzy jej używają), a komentarz `#` — **dlaczego** kod wygląda tak, a nie inaczej
(dla tych, którzy go czytają i zmieniają).

## Adnotacje typów

Adnotacje opisują, czego funkcja oczekuje i co zwraca. Typ parametru piszesz po dwukropku,
a typ wyniku — po strzałce `->` przed dwukropkiem kończącym nagłówek:

```python
def bmi(weight: float, height: float) -> float:
    return weight / height ** 2

def log(message: str) -> None:   # -> None: funkcja niczego nie zwraca
    print(f"[LOG] {message}")
```

Najczęstsze adnotacje:

| adnotacja | znaczenie |
|---|---|
| `int`, `float`, `str`, `bool` | pojedyncza wartość danego typu |
| `list[int]` | lista liczb całkowitych |
| `dict[str, float]` | słownik: klucze to napisy, wartości to floaty |
| `tuple[int, int]` | krotka dokładnie dwóch liczb całkowitych |
| `str \| None` | napis albo `None` |
| `-> None` | funkcja nic nie zwraca |

Umownie `float` w adnotacji akceptuje także `int` — wywołanie `bmi(70, 1.75)` jest w porządku,
choć `70` to `int`.

**Najważniejsze: Python adnotacji nie sprawdza.** To dokumentacja dla ludzi, edytora i narzędzi
w rodzaju `mypy` — program działa dokładnie tak samo z adnotacjami i bez nich:

```python
def repeat(text: str, times: int) -> str:
    return text * times

repeat("ab", 3)   # 'ababab'
repeat(3, 4)      # 12 — żadnego błędu, choć 3 to nie str
```

Jeśli funkcja ma odrzucać złe typy, sprawdź je w kodzie przez `isinstance`, tak jak w module 01.
Zapisane adnotacje odczytasz z atrybutu `__annotations__` — w ten sposób sprawdzą je testy w zadaniu:

```python
bmi.__annotations__
# {'weight': <class 'float'>, 'height': <class 'float'>,
#  'return': <class 'float'>}
```

## Typowe błędy

**Wywołanie bez nawiasów** — sama nazwa to funkcja, a nie jej wynik:

```python
def get_discount():
    return 0.1

# ❌ <function get_discount at 0x...> — funkcja, nie liczba
discount = get_discount
# ✅ 0.1
discount = get_discount()
```

**Adnotacja zamiast sprawdzenia** — `x: float` niczego nie wymusza, więc zły typ wywoła błąd
gdzieś w środku funkcji, z mało czytelnym komunikatem:

```python
def half(x: float) -> float:
    # ❌ half("10") → TypeError:
    #    unsupported operand type(s) for /: 'str' and 'int'
    return x / 2

def half(x: float) -> float:
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        # ✅ jasny komunikat od razu na wejściu
        raise TypeError("x musi być liczbą")
    return x / 2
```

**Krotka typów w adnotacji** — `(int, float)` to zapis dla `isinstance`, a w adnotacji „albo” to `|`:

```python
# ❌ adnotacją staje się zwykła krotka
def half(x: (int, float)) -> float:
    return x / 2

# ✅ int albo float (wystarczyłoby też samo float)
def half(x: int | float) -> float:
    return x / 2
```

**Docstring nie na początku** — napis po innej instrukcji to zwykły napis, a `__doc__` zostaje `None`:

```python
# ❌ area.__doc__ to None
def area(width, height):
    result = width * height
    """Zwraca pole prostokąta."""
    return result

# ✅ pierwsza instrukcja w ciele funkcji
def area(width, height):
    """Zwraca pole prostokąta."""
    return width * height
```

**Argumenty w złej kolejności** — argumenty trafiają do parametrów według pozycji:

```python
def power(base, exponent):
    return base ** exponent

side = 3
# ❌ 8 — to 2 do potęgi 3, a chodziło o pole kwadratu o boku 3
power(2, side)
# ✅ 9
power(side, 2)
```

## Zadanie: przelicznik temperatur

Napisz cztery funkcje z **dokładnie takimi adnotacjami typów** jak w nagłówkach poniżej — test odczyta
je z `__annotations__`. Docstringi są już w kodzie startowym. Wyników nie zaokrąglaj: testy porównują
liczby z niewielką tolerancją.

1. **`to_celsius(value: float, unit: str) -> float`** — zamienia temperaturę `value`, podaną
   w jednostce `unit`, na stopnie Celsjusza:

   | `unit` | skala | wzór |
   |---|---|---|
   | `"C"` | Celsjusza | `value` |
   | `"F"` | Fahrenheita | `(value - 32) * 5 / 9` |
   | `"K"` | Kelvina | `value - 273.15` |

   Przykłady: `to_celsius(212, "F")` → `100.0`, `to_celsius(0, "K")` → `-273.15`.
   - `value`, który nie jest liczbą (`int` albo `float`; `True` i `False` się nie liczą) → `TypeError`,
   - `unit`, który nie jest napisem (np. `None` albo `5`) → `TypeError`,
   - napis inny niż `"C"`, `"F"` i `"K"` — także `"c"`, `""` albo `"Celsius"` → `ValueError`,
   - wynik poniżej zera absolutnego, czyli mniejszy niż `-273.15` (np. `to_celsius(-1, "K")`) →
     `ValueError`. Samo `-273.15` jest jeszcze poprawne.
2. **`from_celsius(celsius: float, unit: str) -> float`** — zamiana w drugą stronę: dla `"C"` wynik
   to `celsius`, dla `"F"` — `celsius * 9 / 5 + 32`, a dla `"K"` — `celsius + 273.15`.
   Przykład: `from_celsius(100, "F")` → `212.0`. Błędy zgłaszaj tak samo jak w `to_celsius`,
   a dla `celsius` mniejszego niż `-273.15` zgłoś `ValueError`.
3. **`convert(value: float, from_unit: str, to_unit: str) -> float`** — zamiana między dowolnymi
   jednostkami: `convert(212, "F", "K")` → `373.15`. Wykorzystaj dwie poprzednie funkcje: najpierw
   zamień temperaturę na stopnie Celsjusza, potem na jednostkę docelową. Wtedy wszystkie błędy
   z punktów 1 i 2 pojawią się same.
4. **`temperature_summary(readings: list[float]) -> tuple[float, float, float]`** — krotka
   `(najniższa, najwyższa, średnia)` dla listy pomiarów:
   `temperature_summary([21.5, 18.0, 25.5])` → `(18.0, 25.5, 21.666666666666668)`.
   Pusta lista → `ValueError`. `readings`, który nie jest listą (np. `None`, liczba albo napis `"21.5"`)
   → `TypeError`.
