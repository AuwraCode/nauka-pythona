# Enkapsulacja i @property

Klasa z poprzedniej lekcji ma słaby punkt: każdy może zmienić jej atrybuty z zewnątrz — także na bzdury.

```python
class Product:
    def __init__(self, name, price):
        if price < 0:
            raise ValueError("cena nie może być ujemna")
        self.name = name
        self.price = price


bread = Product("Chleb", 4.5)
# nikt tego nie sprawdzi — walidacja była tylko w __init__
bread.price = -100
# to też przejdzie
bread.price = "tanio"
```

**Enkapsulacja** to ukrywanie wewnętrznych danych obiektu i wpuszczanie zmian tylko przez kod, który
pilnuje zasad. W Pythonie służą do tego konwencja nazw i właściwości (`@property`).

## Konwencja `_prywatne`

Nazwa zaczynająca się od podkreślenia (`_price`) znaczy: „to szczegół wewnętrzny, nie ruszaj z zewnątrz”.
Python niczego nie blokuje — `bread._price` da się odczytać i zmienić — ale każdy programista Pythona
rozumie ten sygnał, a edytory zwykle nie podpowiadają takich nazw.

Dwa podkreślenia (`__price`) włączają **przekształcanie nazw** (*name mangling*): Python zamienia nazwę
na `_Product__price`, żeby nie zderzyła się z atrybutem o tej samej nazwie w klasie dziedziczącej.
To nie jest prawdziwa prywatność, tylko ochrona przed przypadkową kolizją — na co dzień wystarcza
jedno podkreślenie.

## `@property` — atrybut pod kontrolą

W wielu językach pisze się metody `get_price()` i `set_price(value)`. W Pythonie zostawiasz zwykłą składnię
atrybutu (`bread.price`, `bread.price = 5`), a pod spodem podpinasz metody dekoratorem `@property`:

```python
class Product:
    def __init__(self, name, price):
        self.name = name
        # to już wywołuje setter — walidacja w jednym miejscu
        self.price = price

    @property
    def price(self):          # getter: odczyt bread.price
        return self._price

    @price.setter
    def price(self, value):   # setter: zapis bread.price = value
        if isinstance(value, bool) or not isinstance(
            value, (int, float)
        ):
            raise TypeError("cena musi być liczbą")
        if value < 0:
            raise ValueError("cena nie może być ujemna")
        self._price = value   # prawdziwa wartość leży w _price


bread = Product("Chleb", 4.5)
bread.price             # 4.5
bread.price = 5         # przechodzi przez setter
bread.price = -100      # ValueError: cena nie może być ujemna
bread.price             # 5 — nieudany zapis niczego nie zmienił
Product("Bułka", -1)    # ValueError — __init__ też korzysta z settera
```

Obie metody mają tę samą nazwę co właściwość (`price`); dekorator `@price.setter` dopina setter do
właściwości utworzonej przez `@property`. Sprawdzenie `isinstance(value, bool)` znasz z modułu 01:
`True` i `False` to podtyp `int`, więc bez niego `bread.price = True` przeszłoby jako cena
(`True` zachowuje się jak `1`).

### Co się dzieje przy `bread.price = -100` — krok po kroku

1. Python widzi przypisanie do `bread.price` i zagląda do klasy `Product`: `price` to właściwość, a nie zwykły atrybut.
2. Zamiast zapisać wartość, wywołuje setter: `self` to `bread`, a `value` to `-100`.
3. Setter sprawdza typ (liczba — w porządku), potem zakres: `-100 < 0`, więc zgłasza `ValueError`.
4. Wyjątek przerywa setter **przed** linijką `self._price = value`, więc `_price` ma dalej starą wartość `5`.

| kod | co robi Python |
|---|---|
| `bread.price` | wywołuje getter |
| `bread.price = 5` | wywołuje setter z `value = 5` |
| `Product("Chleb", 4.5)` | wywołuje `__init__`, a w nim `self.price = price` uruchamia setter |
| `bread._price` | zwykły odczyt atrybutu — bez żadnej kontroli |

## Właściwości wyliczane i tylko do odczytu

Getter nie musi zwracać zapisanej wartości — może ją **wyliczyć**. Właściwość bez settera jest tylko do odczytu:

```python
class Rectangle:
    def __init__(self, width, height):
        self.width = width
        self.height = height

    @property
    def area(self):
        return self.width * self.height


box = Rectangle(2, 3)
box.area   # 6
box.width = 10
box.area   # 30 — zawsze aktualne, bo liczone przy każdym odczycie
box.area = 100
# AttributeError: property 'area' of 'Rectangle' object has no setter
```

Wyliczana właściwość może też mieć setter, który **przelicza** wartość z powrotem. Cenę brutto wystarczy
wtedy liczyć z ceny netto — dane są przechowywane tylko raz, więc nie mogą się rozjechać. Dopisz do
klasy `Product` z poprzedniego przykładu:

```python
    VAT = 0.23     # atrybut klasy

    @property
    def gross_price(self):
        return round(self.price * (1 + self.VAT), 2)

    @gross_price.setter
    def gross_price(self, value):
        # przypisanie przez setter price — z jego walidacją
        self.price = value / (1 + self.VAT)


bread = Product("Chleb", 10)
bread.gross_price          # 12.3
bread.gross_price = 24.6
bread.price                # 20.0
bread.gross_price = -1
# ValueError: cena nie może być ujemna — zgłasza go setter price
```

## Nie wydawaj wnętrzności

Właściwość, która zwraca listę z wnętrza obiektu, oddaje **tę samą** listę — kod z zewnątrz może ją
zmienić z pominięciem wszystkich zasad. Zwracaj kopię:

```python
class Team:
    def __init__(self):
        self._members = []

    def join(self, name):
        if name in self._members:
            raise ValueError(f"{name} już jest w zespole")
        self._members.append(name)

    @property
    def members(self):
        return list(self._members)   # kopia — oryginał zostaje w środku


team = Team()
team.join("Ala")
names = team.members
names.append("Ala")                  # zmieniasz tylko kopię
team.members                         # ['Ala']
```

Bez `list(...)` dopisanie do `names` dopisałoby drugą Alę prosto do zespołu — z pominięciem sprawdzenia w `join`.

## Typowe błędy

**Setter zapisuje do samego siebie** — `self.price = value` w setterze `price` znowu wywołuje setter, i tak w kółko:

```python
@price.setter
def price(self, value):
    # ❌ RecursionError: maximum recursion depth exceeded
    self.price = value
    # ✅ zapis do „prywatnego” atrybutu
    self._price = value
```

Ten sam błąd zdarza się w getterze: `return self.price` zamiast `return self._price`.

**`__init__` omija setter** — zapis prosto do `_price` pomija walidację przy tworzeniu obiektu:

```python
def __init__(self, name, price):
    self._price = price     # ❌ Product("Chleb", -5) przejdzie bez błędu
    self.price = price      # ✅ przez setter — z walidacją
```

**Setter pod inną nazwą** — funkcja pod `@price.setter` musi się nazywać `price`:

```python
# ❌ price zostaje bez settera: bread.price = 5 → AttributeError
@price.setter
def set_price(self, value):
    ...

# ✅
@price.setter
def price(self, value):
    ...
```

**Wywoływanie właściwości jak metody** — właściwość odczytujesz bez nawiasów:

```python
box.area()     # ❌ TypeError: 'int' object is not callable
box.area       # ✅ 6
```

**Zła kolejność w `__init__`** — setter, który korzysta z innego atrybutu, musi go już zastać:

```python
def __init__(self, level):
    # ❌ setter level dopisuje do self._log,
    #    którego jeszcze nie ma → AttributeError
    self.level = level
    self._log = []

def __init__(self, level):
    # ✅ najpierw przygotuj to, czego potrzebuje setter
    self._log = []
    self.level = level
```

## Zadanie: termostat

Napisz klasę **`Thermostat`** — termostat, który pozwala ustawić temperaturę od 5 do 30 °C i pamięta
historię ustawień. Prawdziwe dane trzymaj w „prywatnych” atrybutach (np. `_celsius`, `_history`).

1. **`Thermostat(celsius)`** — ustawia temperaturę początkową. Zrób to w `__init__` przez setter
   `celsius`, żeby walidacja była w jednym miejscu.
2. **Właściwość `celsius`** — odczyt zwraca ustawioną temperaturę, zapis ją zmienia.
   Wartość, która nie jest liczbą (`int` albo `float`; `True` i `False` się nie liczą), → `TypeError`.
   Wartość spoza zakresu 5–30 (same granice są dozwolone) → `ValueError`.
   Po nieudanym zapisie temperatura i historia zostają bez zmian.
3. **Właściwość `fahrenheit`** — odczyt zwraca temperaturę w stopniach Fahrenheita: `celsius * 9 / 5 + 32`.
   Zapis przelicza wartość na stopnie Celsjusza (`(fahrenheit - 32) * 5 / 9`) i ustawia ją przez `celsius`
   — z tą samą walidacją: `212` °F to 100 °C, więc → `ValueError`. Wartość, która nie jest liczbą
   (np. `"70"` albo `None`), → `TypeError`.
4. **Właściwość `history`** — tylko do odczytu: lista wszystkich **udanych** ustawień w °C, od temperatury
   początkowej. Zwracaj **kopię** — zmiana zwróconej listy nie może zmienić historii termostatu.
   Przypisanie `thermostat.history = [...]` ma kończyć się `AttributeError` (właściwość bez settera).
   Każdy termostat ma własną historię.

Przykład: po `t = Thermostat(20)` i `t.fahrenheit = 77` odczyt `t.celsius` daje `25.0`,
`t.fahrenheit` daje `77.0`, a `t.history` — `[20, 25.0]`.
