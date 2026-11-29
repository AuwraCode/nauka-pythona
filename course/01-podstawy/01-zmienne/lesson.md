# Zmienne, typy i konwersje

Zmienna to nazwa, pod którą zapamiętujesz wartość. Tworzysz ją zwykłym przypisaniem:

```python
product = "Chleb"   # str   — napis
price = 4.99        # float — liczba zmiennoprzecinkowa
quantity = 3        # int   — liczba całkowita
in_stock = True     # bool  — prawda / fałsz
discount = None     # None  — „brak wartości”
```

Nazwy zmiennych piszemy w stylu `snake_case`: małe litery, słowa rozdzielone podkreśleniem.

## Jak działa przypisanie — krok po kroku

Znak `=` nie znaczy w Pythonie „równa się”, tylko „zapamiętaj pod tą nazwą”. Weź linijkę:

```python
quantity = quantity + 1
```

1. Python **najpierw liczy prawą stronę**: odczytuje obecną wartość `quantity` (3) i dodaje 1 — wychodzi 4.
2. **Dopiero potem** przypina nazwę `quantity` do nowej wartości 4. Stara wartość przestaje mieć znaczenie.

Dlatego taka linijka jest poprawna, choć w matematyce byłaby sprzecznością.

## Typy

Każda wartość ma typ. Podejrzysz go funkcją `type()`, a sprawdzisz funkcją `isinstance()`:

```python
type(4.99)                      # <class 'float'>
isinstance(3, int)              # True
isinstance("3", int)            # False — to napis, nie liczba
isinstance(4.99, (int, float))  # True — krotka typów znaczy „int albo float”
```

Typ decyduje o tym, co robią operatory. Ten sam znak `+` dla liczb dodaje, a dla napisów skleja:

```python
3 + 4        # 7      — dwie liczby: dodawanie
"3" + "4"    # '34'   — dwa napisy: sklejanie
"3" * 2      # '33'   — napis razy liczba: powtórzenie
"3" + 4      # TypeError: can only concatenate str (not "int") to str
```

Ostatnia linijka to typowy błąd: Python nie zgaduje, czy chodzi o liczbę, czy o napis — trzeba
to rozstrzygnąć samodzielnie, zamieniając typ (o tym niżej).

## Konwersje

Dane z formularzy i plików przychodzą jako napisy. Na liczby zamieniasz je funkcjami
`int()` i `float()`, a z powrotem na napis — funkcją `str()`:

```python
int("42")       # 42
float("12.5")   # 12.5
float(" 7 ")    # 7.0  — spacje na brzegach są ignorowane
float("abc")    # ValueError: could not convert string to float: 'abc'
str(3.5)        # '3.5'
```

`float()` nie rozumie polskiego przecinka: `float("12,50")` kończy się błędem `ValueError`.
Trzeba go najpierw zamienić na kropkę. Tak wygląda to krok po kroku:

```python
text = " 12,50 "
step1 = text.strip()              # '12,50' — bez spacji na brzegach
step2 = step1.replace(",", ".")   # '12.50' — kropka zamiast przecinka
value = float(step2)              # 12.5    — wreszcie liczba
```

Metody można łączyć w łańcuch: `text.strip().replace(",", ".")`. Python wykonuje je od lewej
do prawej — każda kolejna metoda dostaje wynik poprzedniej.

## f-stringi i formatowanie liczb

Napis z literą `f` przed cudzysłowem może zawierać wyrażenia w klamrach:

```python
name = "Ala"
items = 3
f"{name} kupiła {items} bułki"   # 'Ala kupiła 3 bułki'
```

Po dwukropku w klamrach podajesz **format**. `.2f` znaczy „liczba z dokładnie dwiema cyframi
po przecinku” (`f` od *fixed point*, `.2` — ile cyfr):

```python
total = 4.99 * 3
f"Do zapłaty: {total:.2f} zł"   # 'Do zapłaty: 14.97 zł'
```

Funkcja `round()` też zaokrągla, ale działa inaczej — i to częste źródło pomyłek:

| wartość | `round(wartość, 2)` | `f"{wartość:.2f}"` |
|---|---|---|
| `12.5` | `12.5` | `'12.50'` |
| `7` | `7` | `'7.00'` |
| `3.14159` | `3.14` | `'3.14'` |

`round()` zwraca **liczbę**, a liczba nie pamięta zer na końcu — `12.50` i `12.5` to dla Pythona
ta sama wartość. Formatowanie `:.2f` zwraca **napis** z dokładnie tyloma cyframi, ile zażądasz.
Do obliczeń używaj `round()`, do wyświetlania kwot — formatowania.

## Funkcje — na razie w pigułce

Zadania w tym kursie to funkcje. `def` tworzy funkcję, parametry to jej dane wejściowe,
a `return` oddaje wynik. Gdy dane są złe, funkcja może **zgłosić błąd** instrukcją
`raise` (szczegóły w module 03):

```python
def double(number):
    if not isinstance(number, (int, float)):
        raise TypeError("number musi być liczbą")
    return number * 2

double(4)      # 8
double("4")    # TypeError: number musi być liczbą
```

Python sam też zgłasza błędy: `None * 2` to `TypeError`, a `float("abc")` to `ValueError`.
Czasem wystarczy pozwolić mu to zrobić, a czasem trzeba sprawdzić typ samodzielnie —
na przykład dlatego, że bez sprawdzenia dostaniesz inny błąd niż oczekiwany.

### `return` a `print`

To dwie zupełnie różne rzeczy: `print` **wypisuje** na ekran, a `return` **oddaje wynik**
temu, kto wywołał funkcję:

```python
def double_print(number):
    print(number * 2)

def double_return(number):
    return number * 2

x = double_print(4)    # na ekranie pojawi się 8, ale x to None
y = double_return(4)   # nic się nie wypisze, ale y to 8
```

Testy sprawdzają to, co funkcja **zwraca**. Funkcja bez `return` zwraca `None` — dlatego
„zwróciło None” w wynikach testów prawie zawsze znaczy, że brakuje `return`.
Pamiętaj też, że `return` od razu kończy funkcję: kod pod nim (na przykład pozostawione `pass`)
nigdy się nie wykona.

## Typowe błędy

**`print` zamiast `return`** — funkcja wypisuje wynik, ale go nie oddaje, więc testy widzą `None`.

```python
def area(width, height):
    print(width * height)    # ❌ zwraca None
    return width * height    # ✅ zwraca wynik
```

**`round()` do wyświetlania kwot** — zgubione zera na końcu:

```python
price = 4.5
f"{round(price, 2)} zł"   # ❌ '4.5 zł'
f"{price:.2f} zł"         # ✅ '4.50 zł'
```

**`int or float` zamiast krotki typów** — `int or float` to po prostu `int`, więc floaty nie przejdą:

```python
isinstance(2.5, int or float)    # ❌ False
isinstance(2.5, (int, float))    # ✅ True
```

**Sklejanie napisu z liczbą przez `+`:**

```python
"Cena: " + 4.5        # ❌ TypeError
"Cena: " + str(4.5)   # ✅ 'Cena: 4.5'
f"Cena: {4.5}"        # ✅ 'Cena: 4.5'
```

**Liczba z przecinkiem prosto do `float()`** — `float("12,50")` to `ValueError`; najpierw `replace(",", ".")`.

## Zadanie: paragon

Napisz cztery funkcje, które przydadzą się przy drukowaniu paragonu.

1. **`gross_price(net, vat_rate)`** — cena brutto `net * (1 + vat_rate)`, zaokrąglona
   do 2 miejsc po przecinku funkcją `round()`. Stawka VAT jest ułamkiem: `0.23` to 23%.
   Przykład: `gross_price(100, 0.23)` → `123.0`.
2. **`format_pln(amount)`** — kwota jako napis z dwoma miejscami po przecinku i dopiskiem „zł”.
   Przykład: `format_pln(12.5)` → `"12.50 zł"`.
   Jeśli `amount` nie jest liczbą (`int` ani `float`), zgłoś `TypeError`.
3. **`parse_amount(text)`** — zamienia napis z kwotą na `float`. Obsłuż przecinek dziesiętny
   i spacje na brzegach. Przykład: `parse_amount(" 12,50 ")` → `12.5`.
   Jeśli `text` nie jest napisem (np. `None` albo liczba), zgłoś `TypeError`.
   Dla napisu, który nie jest liczbą (np. `"abc"` albo `""`), wystarczy `ValueError` zgłoszony przez `float()`.
4. **`receipt_line(name, net, vat_rate)`** — linia paragonu: nazwa, dwukropek i cena brutto.
   Wykorzystaj dwie pierwsze funkcje! Przykład: `receipt_line("Chleb", 5, 0.23)` → `"Chleb: 6.15 zł"`.

Uruchamiaj testy często — komunikaty podpowiedzą, czego jeszcze brakuje.
