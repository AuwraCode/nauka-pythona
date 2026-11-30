# Klasy i obiekty

Do tej pory dane trzymasz w zmiennych, listach i słownikach, a operacje na nich piszesz jako osobne
funkcje. **Klasa** łączy jedno z drugim: opisuje, jakie dane ma dana rzecz i co można z nimi zrobić.
**Obiekt** (instancja) to konkretny egzemplarz zbudowany według tego opisu — klasa jest jak formularz,
a obiekty to jego wypełnione kopie.

```python
class Car:
    def __init__(self, brand, fuel):
        self.brand = brand    # atrybuty — dane tego konkretnego obiektu
        self.fuel = fuel
        self.odometer = 0

    def drive(self, km):      # metoda — funkcja zdefiniowana w klasie
        self.fuel -= km / 20  # 5 litrów na 100 km
        self.odometer += km
        return self.fuel


car = Car("Fiat", 10)
car.brand          # 'Fiat'
car.drive(100)     # 5.0
car.odometer       # 100
```

Nazwy klas piszemy w stylu `PascalCase` (`Car`, `BankAccount`), a atrybuty i metody — w `snake_case`.
Do atrybutów i metod dostajesz się przez kropkę: `car.brand`, `car.drive(100)`.

## Tworzenie obiektu — krok po kroku

Co się dzieje w linijce `car = Car("Fiat", 10)`?

1. Python tworzy nowy, pusty obiekt klasy `Car`.
2. Wywołuje metodę `__init__` i jako pierwszy argument przekazuje jej **ten nowy obiekt** — to właśnie
   `self`. Pozostałe argumenty trafiają do parametrów `brand` i `fuel`.
3. Każde `self.nazwa = wartość` zapisuje atrybut w tym obiekcie. Po `__init__` obiekt ma trzy atrybuty.
4. Gotowy obiekt zostaje przypisany do nazwy `car`. Sam `__init__` niczego nie zwraca — jego zadaniem
   jest tylko przygotowanie obiektu.

Atrybuty obiektu podejrzysz funkcją `vars()` — przydaje się przy szukaniu błędów:

```python
vars(Car("Fiat", 10))    # {'brand': 'Fiat', 'fuel': 10, 'odometer': 0}
```

Metody z podwójnym podkreśleniem na obu końcach nazwy, jak `__init__`, to **metody specjalne** —
Python wywołuje je sam w określonych sytuacjach. Więcej o nich w lekcji 3.

## `self`, czyli „ten obiekt”

`car.drive(100)` to skrót od `Car.drive(car, 100)`: Python sam wstawia obiekt sprzed kropki jako `self`.
Dzięki temu jedna metoda obsługuje każdy obiekt, a każdy obiekt ma **własne** atrybuty:

```python
a = Car("Fiat", 10)
b = Car("Opel", 40)
a.drive(100)
b.drive(200)
```

| linijka | `a.fuel` | `a.odometer` | `b.fuel` | `b.odometer` |
|---|---|---|---|---|
| `a = Car("Fiat", 10)` | 10 | 0 | — | — |
| `b = Car("Opel", 40)` | 10 | 0 | 40 | 0 |
| `a.drive(100)` | 5.0 | 100 | 40 | 0 |
| `b.drive(200)` | 5.0 | 100 | 30.0 | 200 |

Metoda może wywołać inną metodę tego samego obiektu — też przez `self.`:

```python
class Car:
    def __init__(self, brand, fuel):
        self.brand = brand
        self.fuel = fuel
        self.odometer = 0

    def can_drive(self, km):
        return km / 20 <= self.fuel

    def drive(self, km):
        if not self.can_drive(km):
            raise ValueError(f"za mało paliwa na {km} km")
        self.fuel -= km / 20
        self.odometer += km
        return self.fuel


car = Car("Fiat", 10)
car.can_drive(300)   # False — potrzeba 15 litrów
car.drive(300)       # ValueError: za mało paliwa na 300 km
car.fuel             # 10 — nieudana jazda niczego nie zmieniła
```

Zwróć uwagę na kolejność w `drive`: **najpierw sprawdzenie, potem zmiana stanu**. Gdyby paliwo ubywało
przed sprawdzeniem, wyjątek zostawiłby obiekt w połowie zmiany.

## Obiekty i nazwy

Przypisanie nie kopiuje obiektu — tworzy tylko drugą nazwę dla tego samego obiektu.
Czy dwie nazwy wskazują ten sam obiekt, sprawdzisz operatorem `is`:

```python
a = Car("Fiat", 10)
c = a                    # ten sam samochód pod drugą nazwą
c.drive(100)
a.fuel                   # 5.0 — zmianę zrobioną przez c widać przez a
c is a                   # True
Car("Fiat", 10) is Car("Fiat", 10)
# False — dwa osobne obiekty z takimi samymi danymi
```

Tak samo działa przekazanie obiektu do metody: metoda dostaje **ten sam** obiekt, więc może go zmienić.
Gdy metoda przyjmuje inny obiekt, sprawdź jego typ przez `isinstance`, a gdy nie może to być ten sam
obiekt co `self` — porównaj je przez `is`:

```python
isinstance(car, Car)       # True
isinstance("Fiat", Car)    # False — napis to nie samochód
car is car                 # True
```

## Atrybuty klasy

Zmienne zapisane bezpośrednio w ciele klasy (poza metodami) to **atrybuty klasy** — wspólne dla
wszystkich obiektów:

```python
class Car:
    wheels = 4                    # atrybut klasy

    def __init__(self, brand):
        self.brand = brand        # atrybut obiektu


a = Car("Fiat")
b = Car("Opel")
(a.wheels, b.wheels, Car.wheels)  # (4, 4, 4)
```

Python szuka atrybutu najpierw w obiekcie, a gdy go tam nie ma — w klasie. Atrybuty klasy nadają się
na stałe (liczba kół). Na dane, które każdy obiekt ma mieć osobno — zwłaszcza listy i słowniki — to złe
miejsce: lista z ciała klasy jest jedna, wspólna dla wszystkich obiektów.

## Typowe błędy

**Brak `self` w definicji metody** — Python i tak przekazuje obiekt jako pierwszy argument:

```python
class Lamp:
    # ❌ TypeError:
    #    Lamp.turn_on() takes 0 positional arguments but 1 was given
    def turn_on():
        ...

    # ✅
    def turn_on(self):
        ...
```

**Przypisanie bez `self.`** — tworzy zmienną lokalną, która znika po wyjściu z `__init__`:

```python
class Lamp:
    def __init__(self, room):
        # ❌ obiekt nie dostaje atrybutu — później AttributeError
        room = room
        # ✅
        self.room = room
```

**Lista w ciele klasy** — jedna lista dzielona przez wszystkie obiekty:

```python
class Garage:
    cars = []            # ❌ każdy garaż dopisuje do tej samej listy

class Garage:
    def __init__(self):
        self.cars = []   # ✅ każdy garaż dostaje własną, nową listę
```

**Zmiana stanu przed sprawdzeniem** — wyjątek przerywa metodę, ale obiekt jest już zmieniony:

```python
def drive(self, km):
    self.fuel -= km / 20
    if self.fuel < 0:         # ❌ błąd zgłoszony, ale paliwo już „ubyło”
        raise ValueError("za mało paliwa")

def drive(self, km):
    if km / 20 > self.fuel:   # ✅ najpierw sprawdź, potem zmieniaj
        raise ValueError("za mało paliwa")
    self.fuel -= km / 20
```

**Metoda bez nawiasów** — to sama metoda, a nie wynik jej wywołania:

```python
# ❌ zawsze prawda — metoda jako obiekt jest „prawdziwa”
if car.can_drive:
    ...
# ✅ wywołanie zwraca True albo False
if car.can_drive(50):
    ...
```

## Zadanie: konto bankowe

Napisz klasę **`BankAccount`** z konstruktorem i trzema metodami.

1. **`BankAccount(owner, balance=0)`** — zapisuje atrybuty `owner` (właściciel), `balance` (saldo)
   i `history` — listę operacji, na początku pustą i **osobną dla każdego konta**.
   Saldo początkowe, które nie jest liczbą (`int` ani `float`), → `TypeError`; ujemne → `ValueError`.
2. **`deposit(amount)`** — wpłata: zwiększa saldo, dopisuje do historii krotkę `("deposit", amount)`
   i zwraca nowe saldo. `BankAccount("Ala", 100).deposit(50)` → `150`.
3. **`withdraw(amount)`** — wypłata: zmniejsza saldo, dopisuje do historii `("withdraw", amount)` i zwraca
   nowe saldo. Wolno wypłacić całe saldo (zostaje `0`), ale nie więcej: wtedy `ValueError`, a saldo
   i historia zostają bez zmian.
4. **`transfer(other, amount)`** — przelew na konto `other`: wypłata z tego konta i wpłata na tamto
   (wykorzystaj `withdraw` i `deposit` — w historii obu kont pojawią się zwykłe wpisy `"withdraw"`
   i `"deposit"`). Metoda niczego nie zwraca.
   `other`, które nie jest obiektem `BankAccount` (np. napis z imieniem albo `None`), → `TypeError`;
   przelew na to samo konto → `ValueError`; za mało środków → `ValueError`. Przy każdym z tych błędów
   oba konta (saldo i historia) zostają bez zmian.

W `deposit` i `withdraw` kwota, która nie jest liczbą (np. `"50"` albo `None`), → `TypeError`,
a kwota równa zero lub ujemna → `ValueError`.

Przykład: po `a = BankAccount("Ala", 100)`, `b = BankAccount("Olek")` i `a.transfer(b, 30)` saldo `a`
to `70`, saldo `b` to `30`, a `b.history` to `[("deposit", 30)]`.
