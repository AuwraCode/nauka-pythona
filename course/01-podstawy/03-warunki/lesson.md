# Instrukcje warunkowe

`if` wykonuje blok kodu tylko wtedy, gdy warunek jest prawdziwy. Blok wyznaczają **wcięcia**
(4 spacje) — w Pythonie to nie kosmetyka, tylko składnia:

```python
temperature = 31
if temperature > 30:
    label = "upał"
elif temperature > 20:
    label = "ciepło"
else:
    label = "chłodno"
```

## Jak Python czyta `if` / `elif` / `else` — krok po kroku

Dla `temperature = 25`:

1. `temperature > 30`? **Nie** — pomija pierwszy blok.
2. `temperature > 20`? **Tak** — wykonuje `label = "ciepło"`.
3. Pozostałych gałęzi (`else`) **już nie sprawdza** — z całego łańcucha wykonuje się dokładnie jeden blok.

Wniosek: kolejność `elif` ma znaczenie. Python bierze **pierwszy** pasujący warunek, nawet jeśli
dalej byłby trafniejszy:

```python
score = 95
if score >= 50:
    label = "zaliczone"
elif score >= 90:
    label = "celująco"    # nigdy się nie wykona — 95 złapał już pierwszy warunek
```

Przy progach zaczynaj od skrajnej wartości (tu: od 90 w dół) — wtedy każdy kolejny warunek
może zakładać, że poprzednie nie zaszły.

## Prawdziwość wartości

W warunku może stać dowolna wartość, nie tylko `True`/`False`. Za fałsz uznawane są:

| wartość | dlaczego „fałsz” |
|---|---|
| `False`, `None` | brak prawdy / brak wartości |
| `0`, `0.0` | zero |
| `""` | pusty napis |
| `[]` | pusta lista (i inne puste kolekcje) |

Cała reszta to prawda — także `"0"`, `" "` czy `-1`:

```python
name = ""
if not name:
    name = "Anonim"
```

## `is None`

Brak wartości sprawdzaj przez `is None`, a nie `== None`. Uważaj na skrót `if not value:` —
jest prawdziwy także dla `0` i `""`:

```python
def describe(value):
    if value is None:
        return "brak danych"
    return f"wartość: {value}"

describe(0)    # 'wartość: 0' — z `if not value:` wyszłoby 'brak danych'
```

## Wczesny `return`

Zamiast zagnieżdżać `if`-y w `if`-ach, obsłuż przypadki szczególne na początku funkcji
i od razu zwróć wynik:

```python
def shipping_cost(order_value):
    if order_value < 0:
        raise ValueError("wartość zamówienia nie może być ujemna")
    if order_value >= 200:
        return 0.0
    if order_value >= 100:      # tu wiadomo już, że order_value < 200
        return 9.99
    return 14.99
```

Prześledź `shipping_cost(150)`: `150 < 0`? nie. `150 >= 200`? nie. `150 >= 100`? **tak** →
funkcja zwraca `9.99` i kończy działanie. Ostatnia linijka wykona się tylko dla wartości poniżej 100.

## Łączenie warunków

Warunki łączysz przez `and`, `or` i `not`, a kolejność ustalasz nawiasami:

```python
age, is_student = 20, True
if age < 18 or is_student:
    discount = 0.5           # wystarczy jeden z warunków
if age >= 18 and not is_student:
    discount = 0.0           # muszą zajść oba
```

## Wyrażenie warunkowe

Krótkie `if`/`else` mieści się w jednej linii:
`status = "pełnoletni" if age >= 18 else "niepełnoletni"`.

## Pułapka: `bool` to też `int`

`True` zachowuje się jak `1`, a `False` jak `0`: `True + True` daje `2`,
a `isinstance(True, int)` zwraca `True`. Jeśli funkcja ma przyjmować liczby, ale nie wartości
logiczne, sprawdź `bool` osobno — i to **przed** sprawdzeniem `int`:

```python
if isinstance(value, bool) or not isinstance(value, (int, float)):
    raise TypeError("value musi być liczbą")
```

## Typowe błędy

**Zła kolejność progów** — szeroki warunek na początku „zjada” węższe (przykład z `score` wyżej).

**Brak `return` na jednej ze ścieżek** — funkcja dochodzi do końca i zwraca `None`:

```python
def sign(n):
    if n > 0:
        return "dodatnia"
    elif n < 0:
        return "ujemna"
    # ❌ dla 0 funkcja nic nie zwraca → None
    return "zero"    # ✅ każda ścieżka kończy się return
```

**Osobne `if` zamiast `elif`** — kilka bloków wykona się jeden po drugim i ostatni nadpisze wynik:

```python
points = 95
if points >= 90:
    grade = 5
if points >= 50:     # ❌ też prawdziwe dla 95 — grade zmieni się na 3
    grade = 3
```

**`if not value` zamiast `if value is None`** — `0` i `""` też są „fałszywe”.

**`if x == True`** — wystarczy `if x:`; porównywanie z `True` bywa mylące, bo `1 == True`.

**Zapomniany `bool`** — `isinstance(True, int)` to `True`, więc sama kontrola `int` przepuści `True`.

## Zadanie

Napisz trzy funkcje.

1. **`grade(points)`** — ocena z egzaminu za `points` punktów na 100 możliwych:

   | punkty | ocena |
   |---|---|
   | 0–49 | `2.0` |
   | 50–59 | `3.0` |
   | 60–69 | `3.5` |
   | 70–79 | `4.0` |
   | 80–89 | `4.5` |
   | 90–100 | `5.0` |

   `points` może być `int` albo `float` (np. `79.5` → `4.0`). Wartość spoza zakresu 0–100 → `ValueError`.
   Wartość, która nie jest liczbą — w tym `True` i `False` — → `TypeError`.
2. **`years_label(years)`** — liczba lat z poprawną polską odmianą: `"1 rok"`, `"2 lata"`, `"5 lat"`,
   `"12 lat"`, `"22 lata"`, `"0 lat"`. Reguła: „rok” tylko dla 1; „lata”, gdy ostatnia cyfra to 2–4,
   a dwie ostatnie cyfry to nie 12–14; we wszystkich pozostałych przypadkach „lat”.
   Liczba ujemna → `ValueError`; coś innego niż `int` (także `bool`) → `TypeError`.
3. **`ticket_price(age, is_student)`** — cena biletu do muzeum (cena bazowa 20 zł):
   - dzieci poniżej 7 lat — `0.0`,
   - uczniowie i studenci (`is_student=True`) oraz osoby poniżej 18 lat — 50% zniżki, czyli `10.0`,
   - seniorzy od 65 lat — 30% zniżki, czyli `14.0`,
   - pozostali — `20.0`.

   Gdy przysługuje kilka zniżek, wygrywa **najkorzystniejsza** (70-letni student płaci `10.0`).
   Ujemny wiek → `ValueError`; `None` albo napis zamiast wieku → `TypeError`.
