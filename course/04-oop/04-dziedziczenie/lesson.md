# Dziedziczenie

Ciężarówka to pojazd, rower też jest pojazdem. Zamiast pisać trzy niezależne klasy z tym samym kodem,
możesz napisać klasę ogólną i klasy szczegółowe, które **dziedziczą** po niej wszystko i zmieniają tylko to,
co w nich inne. Klasę ogólną nazywa się bazową (rodzicem), a szczegółową — podklasą (dzieckiem).

```python
class Vehicle:
    wheels = 4

    def __init__(self, brand, max_speed):
        self.brand = brand
        self.max_speed = max_speed

    def describe(self):
        return (f"{self.brand} (kół: {self.wheels}), "
                f"do {self.max_speed} km/h")


class Bike(Vehicle):       # Bike dziedziczy po Vehicle
    wheels = 2             # nadpisany atrybut klasy — reszta bez zmian


bike = Bike("Romet", 25)   # __init__ odziedziczony po Vehicle
bike.describe()            # 'Romet (kół: 2), do 25 km/h'
```

Dziedziczenie opisuje relację **„jest”**: rower *jest* pojazdem. Jeśli zdanie „X jest Y” brzmi dziwnie
(„samochód jest silnikiem”), dziedziczenie to zły pomysł — o tym następna lekcja.

## `super()` — rozszerzanie zamiast przepisywania

Podklasa może dodać własne atrybuty. Jej `__init__` zastępuje wtedy `__init__` rodzica, więc trzeba go
wywołać jawnie przez `super()` — niech rodzic ustawi swoje atrybuty, a podklasa dopisze tylko nowe:

```python
class Truck(Vehicle):
    wheels = 6

    def __init__(self, brand, max_speed, max_load):
        # Vehicle ustawia brand i max_speed
        super().__init__(brand, max_speed)
        # a tu tylko to, co nowe
        self.max_load = max_load

    # nadpisana metoda...
    def describe(self):
        # ...rozszerzona o wersję rodzica
        return super().describe() + f", ładowność {self.max_load} t"


truck = Truck("Volvo", 90, 18)
vars(truck)        # {'brand': 'Volvo', 'max_speed': 90, 'max_load': 18}
truck.describe()   # 'Volvo (kół: 6), do 90 km/h, ładowność 18 t'
```

`super().describe()` wywołuje metodę `describe` z klasy rodzica **dla tego samego obiektu** — `self`
Python przekazuje sam, dlatego nie piszesz go w nawiasach.

## Skąd Python bierze metodę — krok po kroku

Python szuka atrybutu po kolei: w obiekcie, w jego klasie, w klasie rodzica i tak dalej, aż do wbudowanej
klasy `object`, po której dziedziczy każda klasa. Tę kolejność pokazuje `Truck.__mro__`:
`(Truck, Vehicle, object)`. Dla obiektu `truck`:

| szukane | w obiekcie `truck` | w klasie `Truck` | w klasie `Vehicle` | wynik |
|---|---|---|---|---|
| `max_load` | jest | | | `18` |
| `wheels` | brak | jest (`6`) | (`4` — nie dochodzi tutaj) | `6` |
| `describe` | brak | jest | | `Truck.describe` |
| `brand` | jest (ustawił go `Vehicle.__init__`) | | | `'Volvo'` |

Wywołanie `truck.describe()` przebiega więc tak:

1. Python znajduje `describe` w klasie `Truck` i wywołuje ją z `self = truck`.
2. `super().describe()` uruchamia `Vehicle.describe` — nadal z `self = truck`.
3. W środku `self.wheels` znowu szuka od obiektu: znajduje `6` w klasie `Truck`, a nie `4` z `Vehicle`.
4. `Vehicle.describe` zwraca `'Volvo (kół: 6), do 90 km/h'`, a `Truck.describe` dokleja ładowność.

## Metoda rodzica woła metodę dziecka

Z punktu 3 wynika ważna rzecz: gdy metoda z klasy bazowej wywołuje `self.coś()`, dostaje wersję
z klasy **obiektu** — także tę nadpisaną w podklasie:

```python
class Vehicle:
    ...
    def speed_limit(self):
        return 140

    def travel_time(self, km):          # napisana raz, w klasie bazowej
        return km / min(self.max_speed, self.speed_limit())


class Truck(Vehicle):
    ...
    def speed_limit(self):              # ciężarówki jeżdżą wolniej
        return 80


Vehicle("Fiat", 150).travel_time(280)
# 2.0 — 280 / min(150, 140)
Truck("Volvo", 90, 18).travel_time(160)
# 2.0 — 160 / min(90, 80): użyty speed_limit z Truck
```

`travel_time` nie wie nic o ciężarówkach, a i tak liczy dla nich poprawnie. Na tym polega
**polimorfizm**: ten sam kod działa z różnymi klasami, bo każdy obiekt sam wie, jak się zachować.
Najlepiej widać to przy liście różnych obiektów:

```python
fleet = [
    Vehicle("Fiat", 150), Bike("Romet", 25), Truck("Volvo", 90, 18)
]
[vehicle.describe() for vehicle in fleet]
# ['Fiat (kół: 4), do 150 km/h', 'Romet (kół: 2), do 25 km/h',
#  'Volvo (kół: 6), do 90 km/h, ładowność 18 t']
```

## `isinstance` i `issubclass`

Obiekt podklasy jest też obiektem klasy bazowej:

```python
isinstance(truck, Truck)       # True
isinstance(truck, Vehicle)     # True — ciężarówka jest pojazdem
isinstance(truck, Bike)        # False
issubclass(Truck, Vehicle)     # True
issubclass(bool, int)
# True — dlatego isinstance(True, int) zwraca True
```

To ostatnie wyjaśnia znaną z modułu 01 pułapkę: `bool` jest podklasą `int`, więc `True` przechodzi
każde sprawdzenie „czy to `int`”.

## Typowe błędy

**Brak `super().__init__()`** — `__init__` podklasy zastępuje `__init__` rodzica, więc jego atrybuty nie powstają:

```python
class Truck(Vehicle):
    def __init__(self, brand, max_speed, max_load):
        # ❌ truck.describe() → AttributeError:
        #    'Truck' object has no attribute 'brand'
        self.max_load = max_load

    def __init__(self, brand, max_speed, max_load):
        # ✅ najpierw rodzic
        super().__init__(brand, max_speed)
        self.max_load = max_load
```

**`self` w nawiasach `super()`** — Python przekazuje go sam:

```python
# ❌ TypeError:
#    Vehicle.__init__() takes 3 positional arguments but 4 were given
super().__init__(self, brand, max_speed)
# ✅
super().__init__(brand, max_speed)
```

**Brak `return` przy rozszerzaniu metody** — wynik `super()` liczy się i przepada:

```python
def describe(self):
    super().describe() + ", przyczepa"           # ❌ metoda zwraca None
    return super().describe() + ", przyczepa"    # ✅
```

**Nazwa klasy zamiast `self`** — wpisana na sztywno klasa bazowa ignoruje to, co nadpisała podklasa:

```python
# ❌ Bike("Romet", 25) pokaże 4 koła
return f"{self.brand} (kół: {Vehicle.wheels})"
# ✅ 2 koła — wartość z klasy obiektu
return f"{self.brand} (kół: {self.wheels})"
```

**Kopiowanie kodu rodzica zamiast `super()`** — kopia rozjedzie się z oryginałem przy pierwszej zmianie
w klasie bazowej:

```python
def describe(self):
    # ❌ kopia z Vehicle
    return (f"{self.brand} (kół: {self.wheels}), "
            f"do {self.max_speed} km/h, ładowność {self.max_load} t")
    # ✅ tylko różnica
    return super().describe() + f", ładowność {self.max_load} t"
```

## Zadanie: pracownicy

Napisz trzy klasy i jedną funkcję.

1. **`Employee(name, monthly_salary)`** — pracownik z atrybutami `name` i `monthly_salary` oraz atrybutem
   **klasy** `role = "pracownik"`. Pensja, która nie jest liczbą (`int` albo `float`), → `TypeError`;
   ujemna → `ValueError` (zero jest dozwolone).
   - **`annual_salary()`** — roczne zarobki, czyli 12 pensji: `Employee("Anna", 5000).annual_salary()` → `60000`.
   - **`describe()`** — opis `"imię (rola): kwota zł rocznie"`, w którym kwota to wynik `annual_salary()`
     z dwoma miejscami po przecinku: `Employee("Anna", 5000).describe()` → `"Anna (pracownik): 60000.00 zł rocznie"`.
2. **`Manager(name, monthly_salary, bonus)`** — podklasa `Employee` z rolą `"kierownik"` i dodatkowym
   atrybutem `bonus` (roczna premia). Konstruktor wywołuje `super().__init__(...)`, więc pensja jest
   sprawdzana tak samo jak u zwykłego pracownika. Premia, która nie jest liczbą, → `TypeError`; ujemna → `ValueError`.
   `annual_salary()` to zarobki zwykłego pracownika **plus** premia — użyj `super().annual_salary()`:
   `Manager("Piotr", 9000, 12000).annual_salary()` → `120000`.
3. **`Intern(name, monthly_salary, months)`** — podklasa `Employee` z rolą `"stażysta"` i atrybutem `months`
   (długość stażu w miesiącach). Pensja jest sprawdzana jak u pracownika. `months`, które nie jest typu `int`
   (np. `3.5`, `3.0` albo `"3"`), → `TypeError`; spoza zakresu 1–12 → `ValueError`.
   `annual_salary()` to pensja razy liczba miesięcy stażu: `Intern("Ola", 3000, 3).annual_salary()` → `9000`.
4. **`total_payroll(employees)`** — suma rocznych zarobków wszystkich osób z listy (dowolnej mieszanki
   powyższych klas); pusta lista → `0`. `None` zamiast listy → `TypeError` (Python zgłosi go sam,
   gdy spróbujesz po nim iterować).

Metodę `describe()` napisz tylko raz, w `Employee` — w podklasach ma sama pokazać właściwą rolę i kwotę:
`Manager("Piotr", 9000, 12000).describe()` → `"Piotr (kierownik): 120000.00 zł rocznie"`,
a `Intern("Ola", 3000, 3).describe()` → `"Ola (stażysta): 9000.00 zł rocznie"`.
