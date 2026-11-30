# Klasy abstrakcyjne i protokoły

Czasem klasa bazowa opisuje tylko **wspólny kształt** podklas: „każde powiadomienie da się wysłać”,
ale samo wysyłanie każda podklasa robi inaczej. Taka klasa nie powinna mieć własnych obiektów —
„powiadomienie w ogóle” nie wie, jak się wysłać.

## Problem: brakująca metoda wychodzi za późno

Najprostszy sposób to metoda, która zgłasza `NotImplementedError`:

```python
class Notifier:
    def send(self, message):
        raise NotImplementedError("podklasa musi zdefiniować send()")


class SmsNotifier(Notifier):
    pass                       # zapomniana metoda send


# obiekt powstaje bez problemu…
sms = SmsNotifier()
# …a błąd wychodzi dopiero tutaj: NotImplementedError
sms.send("Cześć")
```

Błąd pojawia się dopiero przy wywołaniu — może po godzinie działania programu, a może dopiero u klienta.

## `ABC` i `@abstractmethod`

Moduł `abc` (*abstract base classes*) przesuwa ten błąd na moment tworzenia obiektu:

```python
from abc import ABC, abstractmethod


# klasa abstrakcyjna dziedziczy po ABC
class Notifier(ABC):
    @abstractmethod
    def send(self, message):
        """Wysyła jedną wiadomość i zwraca opis wysyłki."""

    # zwykła metoda — korzysta z abstrakcyjnej
    def send_all(self, messages):
        return [self.send(message) for message in messages]


class EmailNotifier(Notifier):
    def __init__(self, address):
        self.address = address

    # implementacja metody abstrakcyjnej
    def send(self, message):
        return f"e-mail do {self.address}: {message}"


Notifier()
# TypeError: Can't instantiate abstract class Notifier without
#            an implementation for abstract method 'send'
EmailNotifier("ala@example.com").send_all(["Cześć", "Do jutra"])
# ['e-mail do ala@example.com: Cześć',
#  'e-mail do ala@example.com: Do jutra']
```

- Metoda z `@abstractmethod` to obietnica: „każda podklasa ją zdefiniuje”. Ciało może zostać puste —
  wystarczy docstring (albo `...`).
- Dopóki jakakolwiek metoda abstrakcyjna nie ma implementacji, klasy nie da się użyć do tworzenia obiektów.
  Dotyczy to także podklas: `SmsNotifier` bez `send` jest nadal abstrakcyjna, więc `SmsNotifier()` zgłosi
  `TypeError` — od razu, a nie przy pierwszym wysłaniu.
- Klasa abstrakcyjna może mieć **zwykłe** metody, jak `send_all`. Piszesz je raz, a działają w każdej podklasie,
  bo korzystają z metod abstrakcyjnych przez `self` (polimorfizm z lekcji o dziedziczeniu).

Gdy metod abstrakcyjnych jest kilka, komunikat wymienia wszystkie brakujące:
`Can't instantiate abstract class Logger without an implementation for abstract methods 'flush', 'log'`.

## Nazwa klasy obiektu

W zwykłej metodzie klasy bazowej przydaje się czasem nazwa klasy, z której naprawdę pochodzi obiekt.
Daje ją `type(self).__name__` — zawsze nazwa klasy obiektu, a nie klasy, w której napisano metodę:

```python
class Notifier(ABC):
    ...
    def label(self):
        return f"[{type(self).__name__}]"


EmailNotifier("ala@example.com").label()    # '[EmailNotifier]'
```

## Protokoły — wystarczy mieć metodę

Python nie wymaga dziedziczenia, żeby obiekt „pasował”: liczy się, czy ma potrzebne metody (*duck typing*
z lekcji o kompozycji). `typing.Protocol` pozwala ten wymóg zapisać — opisuje kształt obiektu bez
żadnej klasy bazowej:

```python
from typing import Protocol, runtime_checkable


@runtime_checkable
class SupportsSend(Protocol):
    # tylko opis: „ma metodę send(message)”
    def send(self, message): ...


class Pigeon:                           # nie dziedziczy po niczym
    def send(self, message):
        return f"gołąb niesie: {message}"


isinstance(Pigeon(), SupportsSend)  # True — ma metodę send
isinstance(EmailNotifier("ala@example.com"), SupportsSend)   # True
isinstance("tekst", SupportsSend)   # False
isinstance(Pigeon(), Notifier)      # False — nie dziedziczy po Notifier
```

Protokół przydaje się w funkcjach, które przyjmują „cokolwiek, co umie X”:

```python
def broadcast(senders, message):
    results = []
    for sender in senders:
        if not isinstance(sender, SupportsSend):
            raise TypeError(
                f"{type(sender).__name__} nie ma metody send()"
            )
        results.append(sender.send(message))
    return results


broadcast([EmailNotifier("ala@example.com"), Pigeon()], "Hej")
# ['e-mail do ala@example.com: Hej', 'gołąb niesie: Hej']
broadcast([Pigeon(), "tekst"], "Hej")
# TypeError: str nie ma metody send()
```

Dwie rzeczy, o których trzeba pamiętać:

1. `isinstance` z protokołem działa tylko z dekoratorem `@runtime_checkable`. Bez niego protokół
   służy wyłącznie narzędziom sprawdzającym typy (np. mypy) i `isinstance` zgłasza `TypeError`.
2. Sprawdzenie w czasie działania patrzy tylko na to, **czy metoda o tej nazwie istnieje** — nie sprawdza
   parametrów ani zwracanego typu.

## `ABC` czy `Protocol`?

| | `ABC` | `Protocol` |
|---|---|---|
| wymaga dziedziczenia | tak | nie — wystarczy mieć metody |
| brak metody wychodzi | przy tworzeniu obiektu (`TypeError`) | w mypy; w czasie działania — przy `isinstance` (z `@runtime_checkable`) |
| wspólny kod (zwykłe metody) | tak, podklasy go dziedziczą | nie — protokół tylko opisuje kształt |
| dobry, gdy… | budujesz własną hierarchię klas | przyjmujesz obiekty z różnych źródeł, także cudze klasy |

Oba narzędzia się nie wykluczają: klasa dziedzicząca po `ABC` może jednocześnie spełniać protokół.

## Typowe błędy

**`@abstractmethod` bez dziedziczenia po `ABC`** — dekorator sam nic nie blokuje:

```python
class Notifier:                  # ❌ Notifier() tworzy się bez błędu
    @abstractmethod
    def send(self, message): ...

class Notifier(ABC):             # ✅ Notifier() → TypeError
    @abstractmethod
    def send(self, message): ...
```

**Literówka w nazwie metody podklasy** — metoda o innej nazwie nie „zalicza” metody abstrakcyjnej:

```python
class SmsNotifier(Notifier):
    # ❌ SmsNotifier() → TypeError:
    #    … without an implementation for abstract method 'send'
    def sned(self, message):
        ...
    # ✅
    def send(self, message):
        ...
```

Tu `ABC` akurat pomaga: bez niego literówka wyszłaby dopiero przy wysyłaniu.

**`isinstance` z protokołem bez `@runtime_checkable`:**

```python
# ❌ isinstance(Pigeon(), SupportsSend) → TypeError: Instance and
#    class checks can only be used with @runtime_checkable protocols
class SupportsSend(Protocol):
    def send(self, message): ...

# ✅
@runtime_checkable
class SupportsSend(Protocol):
    def send(self, message): ...
```

**Wiara, że protokół sprawdza parametry** — `isinstance` widzi tylko nazwę metody, więc o zgodność
parametrów zadbaj sam (albo narzędziem typu mypy):

```python
class BadPigeon:
    # ❌ brak parametru message:
    #    isinstance(BadPigeon(), SupportsSend) → True,
    #    ale BadPigeon().send("Hej") → TypeError:
    #    … takes 1 positional argument but 2 were given
    def send(self):
        return "?"

class Pigeon:
    # ✅ sygnatura zgodna z protokołem
    def send(self, message):
        return f"gołąb niesie: {message}"
```

## Zadanie: figury

Napisz hierarchię figur z klasą abstrakcyjną, protokół i funkcję, która z niego korzysta.

1. **`Shape`** — klasa abstrakcyjna (dziedziczy po `ABC`) z dwiema metodami abstrakcyjnymi: `area()` (pole)
   i `perimeter()` (obwód). Próba utworzenia `Shape()` — albo obiektu podklasy, która nie definiuje
   **obu** metod — ma kończyć się `TypeError` (zadba o to `ABC`).
   Dopisz w niej zwykłą metodę **`describe()`**, która działa dla każdej figury, także dopisanej później:
   `"<nazwa klasy>: pole <pole>, obwód <obwód>"`, z liczbami zaokrąglonymi do 2 miejsc po przecinku (`:.2f`).
   `Circle(1).describe()` → `"Circle: pole 3.14, obwód 6.28"`.
2. **`Circle(radius)`** — koło z atrybutem `radius`: pole π·r², obwód 2·π·r (użyj `math.pi`).
3. **`Rectangle(width, height)`** — prostokąt z atrybutami `width` i `height`: pole `width * height`,
   obwód `2 * (width + height)`.
4. **`Square(side)`** — kwadrat jako podklasa `Rectangle`: konstruktor wywołuje `super().__init__(side, side)`,
   a `area()` i `perimeter()` dziedziczy bez zmian. `Square(2).width` → `2`.

   Wymiary wszystkich figur (promień, boki), które nie są liczbą (`int` albo `float`), → `TypeError`;
   zero albo wartość ujemna → `ValueError`.
5. **`HasArea`** — protokół (`typing.Protocol`) z jedną metodą `area()`, oznaczony `@runtime_checkable`,
   żeby działało `isinstance(obj, HasArea)`. Spełnia go każda figura, ale też każdy inny obiekt z metodą `area()`.
6. **`total_area(items)`** — suma pól wszystkich obiektów z listy. Nie muszą to być figury — wystarczy, że
   spełniają `HasArea` (testy podstawiają też „dywan”, który ma tylko metodę `area()`). Element bez metody
   `area()` (np. napis albo `None`) → `TypeError`. Pusta lista → `0`. `None` zamiast listy → `TypeError`
   (Python zgłosi go sam, gdy spróbujesz po nim iterować).
