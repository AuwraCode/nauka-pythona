# Kompozycja

Dziedziczenie opisuje relację „jest”: ciężarówka *jest* pojazdem. Dużo częściej obiekty łączy jednak
relacja **„ma”**: samochód *ma* silnik, zamówienie *ma* sposób dostawy, stos *ma* listę elementów.
Wtedy zamiast dziedziczyć, obiekt trzyma inne obiekty w atrybutach i zleca im pracę — to **kompozycja**.

## Dlaczego nie dziedziczyć po `list`

Stos to struktura, w której dokładasz i zdejmujesz elementy tylko z góry. Kusi, żeby odziedziczyć po liście:

```python
class Stack(list):
    def push(self, item):
        self.append(item)


stack = Stack()
stack.push(1)
stack.push(2)
stack.insert(0, 99)     # działa — a stos nie powinien na to pozwalać
stack                   # [99, 1, 2]
```

Podklasa dostaje **wszystkie** metody rodzica: `insert`, `sort`, `remove`… Każda z nich może zepsuć
zasady stosu. Z kompozycją stos *ma* listę i sam decyduje, co z niej udostępnić:

```python
class Stack:
    def __init__(self):
        self._items = []            # stos MA listę — schowaną w środku

    def push(self, item):
        self._items.append(item)    # delegacja: pracę wykonuje lista

    def pop(self):
        if not self._items:
            raise IndexError("stos jest pusty")
        return self._items.pop()

    def __len__(self):
        return len(self._items)


stack = Stack()
stack.push(1)
stack.push(2)
stack.pop()             # 2
len(stack)              # 1
stack.insert(0, 99)
# AttributeError: 'Stack' object has no attribute 'insert'
```

Przekazywanie pracy obiektowi-składnikowi to **delegacja**: `push` sam nic nie przechowuje, tylko woła `append` listy.

## Obiekt złożony z obiektów

Składnikiem może być obiekt Twojej własnej klasy:

```python
class Engine:
    def __init__(self, horsepower):
        self.horsepower = horsepower
        self.running = False

    def start(self):
        self.running = True


class Car:
    def __init__(self, brand, engine):
        self.brand = brand
        self.engine = engine          # samochód MA silnik

    def start(self):
        self.engine.start()           # samochód zleca pracę silnikowi
        return (f"{self.brand}: silnik "
                f"{self.engine.horsepower} KM pracuje")


car = Car("Fiat", Engine(70))
car.start()                # 'Fiat: silnik 70 KM pracuje'
car.engine.running         # True
```

## Wymienne składniki

Największa zaleta kompozycji: składnik da się **wymienić**. Zamówienie liczy koszt dostawy, ale sam
sposób liczenia zleca obiektowi dostawy:

```python
class CourierShipping:
    def cost(self, weight_kg):
        return 15 + 2 * weight_kg


class PickupPoint:
    def cost(self, weight_kg):
        return 9.99


class Order:
    def __init__(self, weight_kg, shipping=None):
        self.weight_kg = weight_kg
        self.shipping = shipping        # wymienny składnik (albo None)

    def shipping_cost(self):
        # brak dostawy — odbiór osobisty, za darmo
        if self.shipping is None:
            return 0
        return self.shipping.cost(self.weight_kg)


order = Order(3, CourierShipping())
order.shipping_cost()             # 21
# podmiana składnika w trakcie działania
order.shipping = PickupPoint()
order.shipping_cost()             # 9.99
Order(3).shipping_cost()          # 0
```

Krok po kroku dla `Order(3, CourierShipping()).shipping_cost()`:

1. `self.shipping is None`? Nie — to obiekt `CourierShipping`.
2. `self.shipping.cost(self.weight_kg)` wywołuje `CourierShipping.cost` z `weight_kg = 3`.
3. `15 + 2 * 3` daje `21` — i ten wynik `shipping_cost` oddaje dalej.

`Order` nie sprawdza, jakiej klasy jest dostawa — wystarczy, że ma metodę `cost`. Każdy obiekt z taką
metodą zadziała, także klasa dopisana za rok. To tzw. *duck typing*: „jeśli chodzi jak kaczka i kwacze
jak kaczka, to jest kaczką”. Jak zapisać takie wymaganie formalnie, zobaczysz w lekcji o klasach abstrakcyjnych.

Porównaj to z dziedziczeniem. Dwa sposoby dostawy i trzy sposoby płatności jako podklasy `Order` to
sześć klas (`CourierCardOrder`, `CourierBlikOrder`, `PickupCardOrder`…), a z kompozycją — pięć małych
klas, które łączysz dowolnie:

| | dziedziczenie | kompozycja |
|---|---|---|
| relacja | „jest” (ciężarówka jest pojazdem) | „ma” (zamówienie ma dostawę) |
| nowe zachowanie | nowa podklasa | nowy składnik |
| 2 dostawy × 3 płatności | 6 podklas | 2 + 3 klasy składników |
| zmiana w trakcie działania | niemożliwa — klasa obiektu jest stała | `order.shipping = PickupPoint()` |

Brak składnika sprawdzaj przez `is None`, a nie `if not self.shipping:` — obiekt z `__len__` równym
zero też jest „fałszywy”, a przecież to prawdziwy składnik, a nie jego brak.

## Typowe błędy

**Dziedziczenie po `list` albo `dict` „dla wygody”** — podklasa wystawia na zewnątrz wszystkie metody rodzica:

```python
# ❌ playlist.sort(), playlist.clear() — każdy może wszystko
class Playlist(list):
    ...

class Playlist:
    def __init__(self):
        # ✅ playlista ma listę i sama decyduje, co udostępnić
        self._songs = []
```

**Obiekt-składnik jako wartość domyślna parametru** — tworzy się raz, przy definicji funkcji, i jest wspólny:

```python
# ❌ wszystkie auta bez podanego silnika dzielą JEDEN silnik
def __init__(self, brand, engine=Engine(70)):
    self.engine = engine

# ✅ nowy silnik dla każdego auta
def __init__(self, brand, engine=None):
    self.engine = engine if engine is not None else Engine(70)
```

Skutek wersji ❌: po `a = Car("Fiat")`, `b = Car("Opel")` i `a.engine.start()` także `b.engine.running` to `True`.

**Sprawdzanie klasy składnika zamiast delegacji** — każdy nowy składnik wymaga zmiany w klasie głównej:

```python
# ❌ kolejna dostawa = kolejny elif
if isinstance(self.shipping, CourierShipping):
    return 15 + 2 * self.weight_kg
elif isinstance(self.shipping, PickupPoint):
    return 9.99

# ✅ składnik sam wie, jak liczyć
return self.shipping.cost(self.weight_kg)
```

**Sięganie w głąb składników z zewnątrz** — kod korzystający z obiektu nie powinien znać jego wnętrza:

```python
# ❌ każdy użytkownik Order musi wiedzieć, jak liczy się dostawę
order.shipping.cost(order.weight_kg)
# ✅ Order deleguje sam
order.shipping_cost()
```

## Zadanie: koszyk z rabatem

Napisz trzy klasy, które współpracują przez kompozycję: koszyk **ma** produkty i **może mieć** rabat.

1. **`Product(name, price)`** — produkt z atrybutami `name` i `price`. Cena, która nie jest liczbą
   (`int` albo `float`), → `TypeError`; ujemna → `ValueError` (darmowy produkt za `0` jest w porządku).
2. **`PercentDiscount(percent)`** — rabat procentowy z atrybutem `percent`. Wartość, która nie jest liczbą,
   → `TypeError`; spoza zakresu 0–100 → `ValueError`. Metoda **`apply(amount)`** zwraca kwotę po rabacie
   (bez zaokrąglania): `PercentDiscount(20).apply(50)` → `40.0`.
3. **`Cart(discount=None)`** — koszyk z publicznym atrybutem `discount` (rabat albo `None`; można go
   podmienić w dowolnej chwili). Każdy koszyk ma własną, na początku pustą zawartość.
   - **`add(product, quantity=1)`** — dodaje `quantity` sztuk produktu. Coś, co nie jest `Product`,
     → `TypeError`; `quantity`, które nie jest `int`, → `TypeError`; mniejsze niż 1 → `ValueError`.
     Nieudane dodanie niczego w koszyku nie zmienia. Produkty rozpoznajesz po nazwie: ponowne dodanie
     produktu o tej samej nazwie zwiększa tylko liczbę jego sztuk. Nazwy porównujesz dokładnie —
     `"chleb"` to nie to samo co `"Chleb"` (dotyczy też `remove` i `quantity_of`).
   - **`remove(name)`** — usuwa produkt o tej nazwie (wszystkie sztuki). Gdy go nie ma → `KeyError`.
   - **`quantity_of(name)`** — liczba sztuk produktu o tej nazwie; `0`, gdy nie ma go w koszyku.
   - **`__len__`** — łączna liczba sztuk w koszyku: 2 chleby i 1 mleko to `3`.
   - **`total()`** — suma `cena × liczba sztuk` wszystkich produktów, a gdy `discount` nie jest `None` —
     kwota po `discount.apply(...)`. Wynik zaokrąglij do 2 miejsc funkcją `round()`. Pusty koszyk → `0`.

`Cart` nie może zakładać, że rabat to `PercentDiscount` — ma działać z **każdym** obiektem, który ma
metodę `apply(amount)`. Testy podstawiają też własny rabat „minus 10 zł”.

Przykład: chleb za `4.5` × 2 i mleko za `3.29` × 1 to `total()` → `12.29`; po ustawieniu
`cart.discount = PercentDiscount(10)` → `11.06`.
