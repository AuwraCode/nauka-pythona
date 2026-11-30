# Klasy danych: @dataclass

Wiele klas służy głównie do przechowywania danych. Pisanie dla nich `__init__`, `__repr__` i `__eq__`
to za każdym razem ten sam, nudny kod:

```python
class Book:
    def __init__(self, title, author, pages):
        self.title = title
        self.author = author
        self.pages = pages

    def __repr__(self):
        return (f"Book(title={self.title!r}, author={self.author!r}, "
                f"pages={self.pages!r})")

    def __eq__(self, other):
        if not isinstance(other, Book):
            return NotImplemented
        return (self.title, self.author, self.pages) == (
            other.title, other.author, other.pages
        )
```

Dekorator `@dataclass` z modułu `dataclasses` generuje te metody sam — wystarczy wypisać pola
z adnotacjami typów:

```python
from dataclasses import dataclass


@dataclass
class Book:
    title: str
    author: str
    pages: int


book = Book("Lalka", "Bolesław Prus", 680)
book
# Book(title='Lalka', author='Bolesław Prus', pages=680)
book == Book("Lalka", "Bolesław Prus", 680)
# True
book.pages = 700
# zwykła dataclass pozwala zmieniać pola
```

Polem jest każda zmienna z adnotacją (`title: str`) zapisana w ciele klasy. Kolejność pól wyznacza
kolejność argumentów `__init__`. Metody dopisujesz jak w każdej klasie.

## Adnotacje niczego nie sprawdzają — `__post_init__`

Adnotacja `pages: int` to tylko informacja dla ludzi i narzędzi. Python jej nie pilnuje:

```python
Book(123, None, "dużo")
# Book(title=123, author=None, pages='dużo') — bez żadnego błędu
```

Walidację dopisujesz w metodzie `__post_init__` — wygenerowany `__init__` wywołuje ją sam na końcu:

```python
@dataclass
class Book:
    title: str
    author: str
    pages: int

    def __post_init__(self):
        if not isinstance(self.pages, int):
            raise TypeError("pages musi być liczbą całkowitą")
        if self.pages < 1:
            raise ValueError("książka ma co najmniej 1 stronę")


Book("Lalka", "Bolesław Prus", 0)
# ValueError: książka ma co najmniej 1 stronę
```

Co się dzieje przy `Book("Lalka", "Bolesław Prus", 0)` — krok po kroku:

1. Wygenerowany `__init__` przypisuje pola: `self.title = "Lalka"`, `self.author = "Bolesław Prus"`, `self.pages = 0`.
2. Na końcu wywołuje `self.__post_init__()`.
3. `__post_init__` widzi `pages < 1` i zgłasza `ValueError` — wyjątek przerywa tworzenie obiektu,
   więc kod wywołujący nigdy nie dostanie błędnej książki.

## Wartości domyślne i `field()`

Pola mogą mieć wartości domyślne — tak jak parametry funkcji muszą stać **po** polach bez domyślnych.
Dla list i słowników jest specjalny sposób, `field(default_factory=...)`:

```python
from dataclasses import dataclass, field


@dataclass
class Shelf:
    label: str
    # zwykła wartość domyślna
    capacity: int = 10
    # nowa, pusta lista dla każdej półki
    books: list = field(default_factory=list)


a = Shelf("A")
b = Shelf("B", 5)
a.books.append(Book("Lalka", "Bolesław Prus", 680))
b.books          # [] — każda półka ma własną listę
b                # Shelf(label='B', capacity=5, books=[])
```

Dlaczego nie po prostu `books: list = []`? To ta sama pułapka co lista w ciele klasy albo w parametrze
domyślnym funkcji: jedna lista byłaby wspólna dla wszystkich obiektów. Dataclass chroni Cię przed nią
i zgłasza błąd już przy definicji klasy. `default_factory` dostaje funkcję (`list`), którą wywołuje
przy tworzeniu **każdego** nowego obiektu.

`field()` ma też inne opcje — np. `repr=False` ukrywa pole w `repr`, a `compare=False` pomija je w `==`:

```python
@dataclass
class User:
    login: str
    # hasło nie trafi do logów ani na ekran
    password: str = field(repr=False)


User("ala", "tajne123")    # User(login='ala')
```

## `frozen=True` — obiekty niezmienne

Z `frozen=True` po utworzeniu obiektu nie da się zmienić żadnego pola:

```python
import dataclasses


@dataclass(frozen=True)
class Money:
    amount: int           # w groszach
    currency: str = "PLN"


price = Money(1250)
price
# Money(amount=1250, currency='PLN')
price.amount = 999
# dataclasses.FrozenInstanceError: cannot assign to field 'amount'
```

Blokada działa od razu — także w `__post_init__`, więc w obiekcie `frozen` ta metoda może pola tylko
sprawdzać, a nie przypisywać na nowo (`self.amount = ...` też zgłosi `FrozenInstanceError`).

Po co to wszystko? Niezmienny obiekt jest jak liczba albo napis: można go bezpiecznie przekazywać dalej,
bo nikt go „po drodze” nie zepsuje. Dodatkowo dataclass z `frozen=True` dostaje `__hash__`, więc obiekty mogą być
elementami zbioru i kluczami słownika — zwykła dataclass (z wygenerowanym `__eq__`) tego nie potrafi:

```python
len({Money(100), Money(100), Money(250)})
# 2 — równe obiekty liczą się raz
{Money(100): "tanio"}[Money(100)]
# 'tanio'
{Shelf("A")}
# TypeError: cannot use 'Shelf' as a set element
#            (unhashable type: 'Shelf')
```

„Zmiana” niezmiennego obiektu to utworzenie **nowego** — tak jak metody napisów zwracają nowe napisy.
Wygodnie robi to `dataclasses.replace`, które kopiuje obiekt z podmienionymi polami:

```python
dataclasses.replace(price, amount=999)
# Money(amount=999, currency='PLN')
price
# Money(amount=1250, currency='PLN') — oryginał bez zmian
```

Podsumowanie opcji dekoratora:

| zapis | co dostajesz |
|---|---|
| `@dataclass` | `__init__`, `__repr__`, `__eq__` |
| `@dataclass(frozen=True)` | to samo + blokada zmian (`FrozenInstanceError`) + `__hash__` |
| `@dataclass(order=True)` | dodatkowo `<`, `<=`, `>`, `>=` — pola porównywane po kolei, jak krotki |

## Typowe błędy

**Lista jako zwykła wartość domyślna** — dataclass nie pozwoli na wspólną listę:

```python
# ❌ ValueError: mutable default <class 'list'> for field tags
#    is not allowed: use default_factory
tags: list = []
# ✅
tags: list = field(default_factory=list)
```

**Wywołana fabryka** — `default_factory` potrzebuje funkcji, a nie gotowej listy:

```python
# ❌ TypeError: 'list' object is not callable (przy tworzeniu obiektu)
books: list = field(default_factory=list())
# ✅
books: list = field(default_factory=list)
```

**Pole bez adnotacji** — bez `: typ` zmienna jest zwykłym atrybutem klasy, a nie polem:

```python
# ❌ Book("Lalka", "Bolesław Prus", 680) → TypeError:
#    Book.__init__() takes 3 positional arguments but 4 were given
pages = 0
# ✅
pages: int = 0
```

**Pole bez wartości domyślnej po polu z wartością domyślną** — jak w parametrach funkcji, domyślne idą na koniec:

```python
# ❌ TypeError:
#    non-default argument 'pages' follows default argument 'author'
author: str = "nieznany"
pages: int

# ✅ pola z wartościami domyślnymi na końcu
pages: int
author: str = "nieznany"
```

**Zmiana pola w obiekcie `frozen`** — zamiast zmieniać, utwórz nowy obiekt:

```python
# ❌ FrozenInstanceError
price.amount += 100
# ✅ nowy obiekt
price = dataclasses.replace(price, amount=price.amount + 100)
```

## Zadanie: trasa z punktów

Napisz dwie klasy danych. Szkielet w edytorze ma już dekoratory i część pól — uzupełnij resztę.

**`Point`** — niezmienny punkt na płaszczyźnie: `@dataclass(frozen=True)` z polami `x` i `y`.

1. `__post_init__`: `x` albo `y`, które nie jest liczbą (`int` albo `float`; `True` i `False` się
   nie liczą), → `TypeError`.
2. Dataclass daje Ci za darmo `__init__`, `__repr__` (`Point(x=1, y=2)`) i `__eq__`, a `frozen=True` —
   także haszowanie (punkty mogą być elementami zbioru) i blokadę zmian: `point.x = 5` ma zgłaszać
   `dataclasses.FrozenInstanceError`.
3. **`distance_to(other)`** — odległość do innego punktu, czyli √((x₂ − x₁)² + (y₂ − y₁)²); wygodnie
   policzysz ją przez `math.hypot(dx, dy)`. `Point(0, 0).distance_to(Point(3, 4))` → `5.0`.
   `other`, który nie jest `Point` (np. krotka `(3, 4)` albo `None`), → `TypeError`.
4. **`moved(dx, dy)`** — **nowy** punkt przesunięty o `dx` i `dy`; oryginał się nie zmienia:
   `Point(1, 2).moved(3, -1)` → `Point(x=4, y=1)`.

**`Route`** — trasa: zwykła (zmienna) `@dataclass` z polami `name` i `points`.

1. `points` to lista punktów, domyślnie **pusta i osobna dla każdej trasy**: `repr(Route("Spacer"))` →
   `"Route(name='Spacer', points=[])"`. Listę można też podać od razu: `Route("Spacer", [Point(0, 0), Point(3, 4)])`.
2. `__post_init__`: element początkowej listy `points`, który nie jest `Point`, → `TypeError`.
3. **`add(point)`** — dopisuje punkt na koniec trasy; coś, co nie jest `Point`, → `TypeError`.
4. **`length()`** — suma odległości między kolejnymi punktami trasy. Trasa z mniej niż dwoma punktami ma
   długość `0`. Dla punktów (0, 0) → (3, 4) → (3, 0) to 5 + 4 = `9.0`.
5. **`unique_points()`** — liczba **różnych** punktów na trasie: punkt odwiedzony kilka razy liczy się raz.
   Dla (0, 0) → (1, 0) → (0, 0) wynik to `2`.
