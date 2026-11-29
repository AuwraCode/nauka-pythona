# Operatory i liczby

## Arytmetyka

```python
7 + 2    # 9
7 - 2    # 5
7 * 2    # 14
7 / 2    # 3.5 — zwykłe dzielenie zawsze daje float
7 // 2   # 3   — dzielenie całkowite (zaokrągla w dół)
7 % 2    # 1   — reszta z dzielenia (modulo)
7 ** 2   # 49  — potęga
```

Zwróć uwagę na `/`: nawet `10 / 5` daje `2.0`, a nie `2`. Jeśli potrzebujesz liczby całkowitej,
użyj `//`.

Dzielenie przez zero kończy się błędem `ZeroDivisionError` — również dla `//` i `%`.

## Kolejność działań — krok po kroku

Kolejność jest taka jak w matematyce: najpierw `**`, potem `*`, `/`, `//`, `%`, na końcu `+` i `-`.
Tak Python liczy `2 + 3 * 4 ** 2`:

```python
2 + 3 * 4 ** 2
# 1. potęga:     4 ** 2 = 16   →  2 + 3 * 16
# 2. mnożenie:   3 * 16 = 48   →  2 + 48
# 3. dodawanie:  2 + 48 = 50
```

Nawiasy zmieniają kolejność: `(2 + 3) * 4` to `20`. W razie wątpliwości dodaj nawiasy —
kod będzie też czytelniejszy.

## `//` i `%` — rozbijanie liczby na części

`//` mówi, ile **pełnych** razy jedna liczba mieści się w drugiej, a `%` — ile **zostaje**.
Przykład: ile to godzin i minut, 1000 minut?

```python
minutes = 1000
hours = minutes // 60   # 16 — tyle pełnych godzin
rest = minutes % 60     # 40 — tyle minut zostaje
# sprawdzenie: 16 * 60 + 40 == 1000
```

Przy kilku jednostkach zaczynasz od największej, a resztę rozbijasz dalej — dokładnie tak,
jak liczy się to na kartce. Reszta z dzielenia przez 2 mówi też, czy liczba jest parzysta:
`n % 2 == 0`.

## Liczby zmiennoprzecinkowe nie są dokładne

Komputer zapisuje ułamki w systemie dwójkowym, a niektórych (jak 0,1) nie da się zapisać dokładnie:

```python
0.1 + 0.2              # 0.30000000000000004
0.1 + 0.2 == 0.3       # False!
round(0.1 + 0.2, 2)    # 0.3
```

Dlatego pieniądze zaokrągla się do groszy, a floatów nie porównuje się bezpośrednio przez `==`.
Druga niespodzianka: `round()` w Pythonie zaokrągla „połówki” do parzystej cyfry —
`round(2.5)` to `2`, a `round(3.5)` to `4`.

## Porównania

```python
3 == 3          # True  — porównanie (pojedyncze = to przypisanie!)
3 != 4          # True
2 < 5 <= 5      # True  — porównania można łączyć w łańcuch
0 <= x < 10     # „x należy do przedziału [0, 10)”
```

## Operatory logiczne — krok po kroku

`and` — oba warunki, `or` — co najmniej jeden, `not` — zaprzeczenie. Dla `age = 70`:

```python
age >= 18 and age < 65
# 1. age >= 18  → True
# 2. age < 65   → False
# 3. True and False → False
```

Python liczy tylko tyle, ile musi: jeśli lewa strona `and` jest fałszywa, prawej w ogóle nie
sprawdza. Dzięki temu `x != 0 and 10 / x > 1` nie wywoła dzielenia przez zero.

Pierwszeństwo: najpierw `not`, potem `and`, na końcu `or`. Złożone warunki ujmuj w nawiasy:
`a and (b or c)` to co innego niż `(a and b) or c`.

## Przydatne funkcje i formaty

```python
abs(-5)            # 5
round(2.567, 1)    # 2.6
min(3, 7, 1)       # 1
max(3, 7, 1)       # 7
f"{5:02}"          # '05' — co najmniej 2 cyfry, uzupełnione zerami
f"{5:2}"           # ' 5' — 2 znaki, uzupełnione spacją
```

## TypeError a ValueError

`TypeError` znaczy „zły typ”, a `ValueError` — „dobry typ, ale niedozwolona wartość”
(np. ujemna liczba sekund). Zgłaszasz je tak samo:

```python
if seconds < 0:
    raise ValueError("seconds nie może być ujemne")
```

Sprawdzaj błędne dane **na początku** funkcji, zanim cokolwiek policzysz.

## Typowe błędy

**`/` zamiast `//`** — wynik jest floatem, nawet gdy dzieli się bez reszty:

```python
hours = 7200 / 3600     # ❌ 2.0
hours = 7200 // 3600    # ✅ 2
```

**`x == 1 or 2` jest zawsze prawdziwe** — `or` porównuje całe wyrażenia, nie wartości:

```python
x = 5
x == 1 or 2            # ❌ 2, czyli „prawda” — bo `x == 1` jest False, więc or zwraca 2
x == 1 or x == 2       # ✅ False
x in (1, 2)            # ✅ False — krócej
```

**Dzielenie przed sprawdzeniem zera** — błąd poleci, zanim dojdziesz do warunku:

```python
def average(total, count):
    result = total / count      # ❌ ZeroDivisionError, gdy count == 0
    if count == 0:
        raise ValueError("count musi być większe od zera")
    return result
```

Najpierw warunek, potem dzielenie.

**Brak zer wiodących w czasie** — `f"{minutes}"` dla 5 da `5`, a zegar potrzebuje `05`: `f"{minutes:02}"`.

**`=` zamiast `==` w warunku** — `if x = 5:` to `SyntaxError`; porównanie to `==`.

## Zadanie

Napisz cztery funkcje.

1. **`is_leap_year(year)`** — `True`, jeśli rok jest przestępny. Rok jest przestępny, gdy dzieli się
   przez 4, ale nie przez 100 — chyba że dzieli się przez 400. Czyli 2024 tak, 2023 nie, 1900 nie, 2000 tak.
   Funkcja zwraca wartość logiczną (`True`/`False`). Jeśli `year` nie jest typu `int`
   (np. `2024.0` albo `"2024"`), zgłoś `TypeError`.
2. **`format_duration(seconds)`** — czas w formacie `H:MM:SS`: `format_duration(3725)` → `"1:02:05"`,
   `format_duration(59)` → `"0:00:59"`. Minuty i sekundy są zawsze dwucyfrowe (w f-stringu: `{minutes:02}`),
   godziny nie mają limitu: `90000` → `"25:00:00"`.
   Jeśli `seconds` nie jest typu `int`, zgłoś `TypeError`; jeśli jest ujemne — `ValueError`.
3. **`split_bill(total, people)`** — kwota na osobę przy równym podziale rachunku, zaokrąglona do 2 miejsc
   po przecinku: `split_bill(100, 3)` → `33.33`.
   Jeśli `people` jest mniejsze niż 1 albo `total` jest ujemne, zgłoś `ValueError` — a nie `ZeroDivisionError`!
4. **`clamp(value, low, high)`** — „przycina” wartość do przedziału od `low` do `high`:
   `clamp(15, 0, 10)` → `10`, `clamp(-3, 0, 10)` → `0`, `clamp(5, 0, 10)` → `5`.
   Jeśli `low > high`, zgłoś `ValueError`.
