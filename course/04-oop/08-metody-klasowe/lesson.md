# Metody klasowe i statyczne

Wszystkie dotychczasowe metody działały na konkretnym obiekcie — dostawały go jako `self`. Python zna
jeszcze dwa rodzaje metod: **klasowe**, które dostają klasę, i **statyczne**, które nie dostają niczego.

| rodzaj | dekorator | pierwszy parametr | wywołanie | do czego służy |
|---|---|---|---|---|
| metoda obiektu | — | `self` — obiekt | `obj.method()` | praca na danych obiektu |
| metoda klasowa | `@classmethod` | `cls` — klasa | `Klasa.method()` | alternatywne konstruktory, atrybuty klasy |
| metoda statyczna | `@staticmethod` | brak | `Klasa.method()` albo `obj.method()` | funkcja pomocnicza powiązana tematem z klasą |

## Alternatywne konstruktory

Klasa ma jeden `__init__`, a dane często przychodzą w różnych postaciach: liczba sekund, liczba minut,
napis `"1:30"`. Zamiast jednego `__init__` z masą `if`-ów piszesz kilka **metod klasowych**, z których
każda przerabia swoje dane i tworzy obiekt:

```python
class Duration:
    def __init__(self, seconds):
        if not isinstance(seconds, int):
            raise TypeError("seconds musi być liczbą całkowitą")
        if seconds < 0:
            raise ValueError("czas nie może być ujemny")
        self.seconds = seconds

    def __repr__(self):
        return f"{type(self).__name__}({self.seconds})"

    @classmethod
    def from_minutes(cls, minutes):
        # cls to klasa, na której wywołano metodę
        return cls(minutes * 60)


Duration(90)                 # Duration(90)
Duration.from_minutes(2)     # Duration(120)
```

`Duration.from_minutes(2)` działa tak: Python wywołuje `from_minutes` z `cls = Duration` i `minutes = 2`,
a `cls(120)` to po prostu `Duration(120)` — ze zwykłym `__init__` i jego walidacją.

Tak samo działają alternatywne konstruktory wbudowanych typów, np. `dict.fromkeys(["a", "b"], 0)` →
`{'a': 0, 'b': 0}`. Nazwy zaczynające się od `from_` to umowny sygnał „to tworzy nowy obiekt”.

## Dlaczego `cls(...)`, a nie `Duration(...)`

Metoda klasowa dostaje klasę, **na której ją wywołano** — także podklasę:

```python
class Lap(Duration):   # okrążenie to szczególny rodzaj czasu
    pass


Lap.from_minutes(1)    # Lap(60) — cls to Lap, więc powstało okrążenie
```

Gdyby `from_minutes` miało w środku na sztywno `return Duration(minutes * 60)`, `Lap.from_minutes(1)`
zwróciłoby `Duration(60)`, a nie okrążenie — podklasa straciłaby swój typ.

## `@staticmethod` — funkcja pomocnicza w klasie

Metoda statyczna nie dostaje ani obiektu, ani klasy. To zwykła funkcja, którą trzymasz w klasie, bo
tematycznie do niej należy. Dobrym przykładem jest sprawdzanie formatu danych przed utworzeniem obiektu:

```python
class Duration:
    ...
    @staticmethod
    def is_valid(text):
        """Czy napis ma postać m:ss, np. '1:30'?"""
        if not isinstance(text, str) or text.count(":") != 1:
            return False
        minutes, seconds = text.split(":")
        return (minutes.isdigit() and len(seconds) == 2
                and seconds.isdigit() and int(seconds) < 60)

    @classmethod
    def parse(cls, text):
        # metoda statyczna wywołana przez cls
        if not cls.is_valid(text):
            raise ValueError(f"zły format czasu: {text!r}")
        minutes, seconds = text.split(":")
        return cls(int(minutes) * 60 + int(seconds))


Duration.is_valid("1:75")  # False — 75 sekund to nie jest poprawne „ss”
Duration.parse("1:30")     # Duration(90)
Duration.parse("90 s")     # ValueError: zły format czasu: '90 s'
Lap.parse("0:45")          # Lap(45)
```

`Duration.parse("1:30")` krok po kroku:

1. Python wywołuje `parse` z `cls = Duration` i `text = "1:30"`.
2. `cls.is_valid("1:30")`: jeden dwukropek, `"1"` to cyfry, `"30"` to dwie cyfry i mniej niż 60 → `True`.
3. `"1:30".split(":")` daje `['1', '30']`, więc `minutes = '1'`, a `seconds = '30'`.
4. `int('1') * 60 + int('30')` to `90`, a `cls(90)` tworzy `Duration(90)` — przez zwykły `__init__`.

Metodę statyczną możesz wywołać na klasie (`Duration.is_valid(...)`) i na obiekcie (`Duration(5).is_valid(...)`)
— w obu przypadkach działa tak samo, bo nie korzysta ani z `self`, ani z `cls`.

## Metody klasowe i atrybuty klasy

Metoda klasowa przydaje się też do pracy z atrybutami klasy — wspólnymi dla wszystkich obiektów:

```python
class Ticket:
    issued = 0                       # atrybut klasy: wspólny licznik

    def __init__(self):
        Ticket.issued += 1           # zmiana atrybutu KLASY
        self.number = Ticket.issued

    @classmethod
    def reset(cls):
        cls.issued = 0


a = Ticket()
b = Ticket()
(a.number, b.number, Ticket.issued)  # (1, 2, 2)
Ticket.reset()
Ticket().number                      # 1
```

## Liczby szesnastkowe

W zadaniu przyda się zapis szesnastkowy (cyfry `0`–`9` i litery `a`–`f`), w którym zapisuje się kolory
na stronach internetowych: `#ff8800` to trzy liczby od 0 do 255, po dwie cyfry na każdą.

```python
int("ff", 16)
# 255 — napis szesnastkowy na liczbę (drugi argument to podstawa)
int("FF", 16)     # 255 — wielkość liter nie ma znaczenia
f"{255:x}"        # 'ff' — liczba na napis szesnastkowy
f"{10:x}"         # 'a'
f"{10:02x}"
# '0a' — co najmniej 2 znaki, uzupełnione zerem (jak :02 z modułu 01)

import string
string.hexdigits  # '0123456789abcdefABCDEF' — wszystkie dozwolone znaki
"g" in string.hexdigits    # False
```

Rozbiór `"#1a2b3c"` na trzy liczby:

| wycinek | napis | `int(napis, 16)` |
|---|---|---|
| `text[1:3]` | `'1a'` | 1 · 16 + 10 = `26` |
| `text[3:5]` | `'2b'` | 2 · 16 + 11 = `43` |
| `text[5:7]` | `'3c'` | 3 · 16 + 12 = `60` |

## Typowe błędy

**Nazwa klasy zamiast `cls`** — alternatywny konstruktor gubi podklasy:

```python
@classmethod
def from_minutes(cls, minutes):
    # ❌ Lap.from_minutes(1) → Duration(60)
    return Duration(minutes * 60)
    # ✅ Lap.from_minutes(1) → Lap(60)
    return cls(minutes * 60)
```

**Brak parametru `cls`** — Python i tak przekazuje klasę jako pierwszy argument:

```python
# ❌ Duration.from_minutes(2) → TypeError: Duration.from_minutes()
#    takes 1 positional argument but 2 were given
@classmethod
def from_minutes(minutes):
    ...

# ✅
@classmethod
def from_minutes(cls, minutes):
    ...
```

**`self` w metodzie statycznej** — metoda statyczna niczego nie dostaje automatycznie:

```python
# ❌ Duration.is_valid("1:30") → TypeError:
#    Duration.is_valid() missing 1 required positional argument: 'text'
@staticmethod
def is_valid(self, text):
    ...

# ✅
@staticmethod
def is_valid(text):
    ...
```

**`self.licznik += 1` zamiast zmiany atrybutu klasy** — tworzy atrybut obiektu, a licznik klasy stoi w miejscu:

```python
def __init__(self):
    # ❌ każdy bilet dostaje numer 1, a Ticket.issued zostaje 0
    self.issued += 1
    # ✅ zmienia wspólny licznik
    Ticket.issued += 1
```

**Walidacja przez `int(..., 16)`** — `int` przyjmuje więcej, niż się wydaje, więc „udana konwersja”
nie znaczy „poprawny format”:

```python
int("0x12", 16)    # ❌ 18 — przedrostek 0x przechodzi
int("-1", 16)      # ❌ -1 — znak minus też
int("1_0", 16)     # ❌ 16 — podkreślenia też

# ✅ False — sprawdzaj znak po znaku,
#    a int(..., 16) wołaj na sprawdzonym napisie
"x" in string.hexdigits
```

## Zadanie: kolory

Napisz klasę **`Color`** — kolor RGB.

1. **`Color(r, g, b)`** — zapisuje atrybuty `r`, `g` i `b`. Każda składowa to liczba całkowita od 0 do 255:
   wartość, która nie jest `int` (np. `1.5`, `"255"`, `None`, a także `True`), → `TypeError`;
   liczba spoza zakresu → `ValueError`.
2. **`to_hex()`** — kolor jako napis `"#rrggbb"`: każda składowa dwiema cyframi szesnastkowymi, małymi
   literami. `Color(255, 136, 0).to_hex()` → `"#ff8800"`, `Color(1, 2, 3).to_hex()` → `"#010203"`.
3. **`is_valid_hex(text)`** — metoda **statyczna**: `True`, gdy `text` jest napisem postaci `#` i dokładnie
   6 cyfr szesnastkowych (wielkość liter bez znaczenia); w każdym innym przypadku `False` — także dla `None`
   albo liczby (bez wyjątku). `Color.is_valid_hex("#FF8800")` → `True`, `Color.is_valid_hex("ff8800")` → `False`,
   `Color.is_valid_hex("#0x1234")` → `False`. Działa wywołana zarówno na klasie, jak i na obiekcie.
4. **`from_hex(text)`** — metoda **klasowa**, alternatywny konstruktor: `Color.from_hex("#ff8800")` → kolor
   o składowych `(255, 136, 0)`. Wartość, która nie jest napisem, → `TypeError`; napis w złym formacie →
   `ValueError` (wykorzystaj `is_valid_hex`).
5. **`gray(level)`** — metoda **klasowa**: odcień szarości, `Color.gray(128)` → kolor `(128, 128, 128)`.
   Walidację zostaw konstruktorowi: `Color.gray(300)` → `ValueError`, `Color.gray("128")` → `TypeError`.

Obie metody klasowe mają działać także w podklasach: dla `class BrandColor(Color): ...` wywołania
`BrandColor.from_hex("#ff8800")` i `BrandColor.gray(10)` zwracają obiekty `BrandColor`, a nie `Color`.
