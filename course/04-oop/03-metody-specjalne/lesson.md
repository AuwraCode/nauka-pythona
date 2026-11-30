# Metody specjalne

Obiekt klasy bez metod specjalnych mało o sobie mówi i dziwnie się porównuje:

```python
class Card:
    def __init__(self, rank, suit):
        # 2–14 (11 = walet, 12 = dama, 13 = król, 14 = as)
        self.rank = rank
        self.suit = suit


card = Card(12, "kier")
print(card)
# <__main__.Card object at 0x...>
Card(12, "kier") == Card(12, "kier")
# False — domyślnie == sprawdza, czy to TEN SAM obiekt
```

Wbudowane operacje — `print`, `==`, `<`, `len()` — wywołują pod spodem **metody specjalne**
(*dunder methods*, od *double underscore*). Gdy zdefiniujesz je w swojej klasie, Twoje obiekty zaczną
działać jak wbudowane typy.

| kod | co wywoła Python |
|---|---|
| `repr(x)`, element listy w `print([x])` | `x.__repr__()` |
| `str(x)`, `print(x)`, `f"{x}"` | `x.__str__()`, a gdy go brak — `x.__repr__()` |
| `x == y` | `x.__eq__(y)` |
| `x != y` | `x.__ne__(y)` — domyślnie odwrotność `__eq__` |
| `x < y` | `x.__lt__(y)` |
| `x > y` | `x.__gt__(y)`, a gdy go brak — `y.__lt__(x)` |
| `len(x)` | `x.__len__()` |
| `bool(x)`, `if x:` | `x.__bool__()`, a gdy go brak — `len(x) != 0` |

## `__repr__` i `__str__`

```python
class Card:
    NAMES = {11: "walet", 12: "dama", 13: "król", 14: "as"}

    def __init__(self, rank, suit):
        self.rank = rank
        self.suit = suit

    def __repr__(self):
        return f"Card({self.rank!r}, {self.suit!r})"

    def __str__(self):
        name = self.NAMES.get(self.rank, str(self.rank))
        return f"{name} {self.suit}"


card = Card(12, "kier")
repr(card)        # "Card(12, 'kier')"
str(card)         # 'dama kier'
print(card)       # dama kier
print([card])
# [Card(12, 'kier')] — lista pokazuje swoje elementy przez repr!
f"{card}"         # 'dama kier'
f"{card!r}"       # "Card(12, 'kier')"
```

- `__repr__` jest dla programisty: ma jednoznacznie pokazać, co to za obiekt — najlepiej jako kod, który
  go odtworzy. Stąd `!r` w f-stringu: wstawia `repr` wartości, więc napisy dostają cudzysłowy (`'kier'`),
  a liczby zostają liczbami.
- `__str__` jest dla użytkownika: czytelny opis bez szczegółów technicznych.

Obie metody muszą **zwracać** napis — nie wypisywać go. Cudzysłowy dobiera sam `repr`: zwykle są to
apostrofy, ale gdy apostrof jest w środku napisu, `repr` przełącza się na cudzysłów podwójny:

```python
print(repr("kier"))       # 'kier'
print(repr("Don't"))      # "Don't"
```

## `__eq__` — równość

```python
class Card:
    ...
    def __eq__(self, other):
        if not isinstance(other, Card):
            return NotImplemented
        return self.rank == other.rank and self.suit == other.suit


Card(12, "kier") == Card(12, "kier")   # True
Card(12, "kier") != Card(13, "kier")
# True — __ne__ Python wyliczy sam z __eq__
Card(12, "kier") == "dama kier"        # False
```

`NotImplemented` to specjalna wartość, która znaczy „nie umiem porównać z tym typem”. Python próbuje
wtedy porównania z drugiej strony (`"dama kier".__eq__(card)`), a gdy i to się nie uda, dla `==`
zwraca po prostu `False`. Uwaga: `NotImplemented` się **zwraca** (`return`), a nie zgłasza (`raise`).

## `__lt__` — porządek i sortowanie

`sorted()`, `min()` i `max()` porównują elementy operatorem `<`. Wystarczy więc `__lt__`, żeby listę
kart dało się posortować:

```python
class Card:
    ...
    def __lt__(self, other):
        if not isinstance(other, Card):
            return NotImplemented
        return (self.rank, self.suit) < (other.rank, other.suit)


cards = [Card(14, "pik"), Card(10, "kier"), Card(10, "karo")]
sorted(cards)
# [Card(10, 'karo'), Card(10, 'kier'), Card(14, 'pik')]
max(cards)
# Card(14, 'pik')
Card(10, "kier") > Card(9, "pik")
# True — Python zamienia to na Card(9, 'pik') < Card(10, 'kier')
Card(10, "kier") < 5
# TypeError: '<' not supported between instances of 'Card' and 'int'
```

Tu `NotImplemented` daje inny skutek niż przy `==`: dla `<` nie ma sensownej odpowiedzi zastępczej,
więc Python zgłasza `TypeError` — dokładnie tak jak przy `"a" < 5`.

Operatory `<=` i `>=` nie wyliczą się same z `__lt__` i `__eq__`. Jeśli ich potrzebujesz, dopisz je
albo dodaj nad klasą dekorator `@functools.total_ordering`, który uzupełni brakujące porównania.

### Porównywanie krotek — krok po kroku

`(self.rank, self.suit) < (other.rank, other.suit)` porównuje krotki element po elemencie, jak słowa
w słowniku: o wyniku decyduje pierwsza para, która się różni.

| porównanie | pierwsza para | druga para | wynik |
|---|---|---|---|
| `(10, 'kier') < (14, 'pik')` | 10 < 14 → rozstrzyga | — | `True` |
| `(10, 'kier') < (10, 'karo')` | 10 == 10 → dalej | `'kier' < 'karo'` → nie | `False` |
| `(10, 'karo') < (10, 'kier')` | 10 == 10 → dalej | `'karo' < 'kier'` → tak | `True` |
| `(10, 'kier') < (10, 'kier')` | równe | równe | `False` |

Dzięki temu jedno wyrażenie obsługuje kryterium główne (wartość karty) i rozstrzyga remisy (kolor).

## `__len__` i prawdziwość

```python
class Deck:
    def __init__(self):
        self.cards = []

    def add(self, card):
        self.cards.append(card)

    def __len__(self):
        return len(self.cards)


deck = Deck()
len(deck)          # 0
bool(deck)
# False — bez __bool__ Python pyta __len__, a 0 znaczy „pusty”,
# czyli fałsz
deck.add(Card(14, "pik"))
len(deck)          # 1
if deck:
    print("są karty")      # wypisze: są karty
```

`__len__` musi zwracać nieujemną liczbę całkowitą — `len()` zgłosi `TypeError`, jeśli dostanie
np. `None` albo `2.5`.

## Typowe błędy

**`print` zamiast `return` w `__str__` i `__repr__`:**

```python
def __str__(self):
    # ❌ TypeError: __str__ returned non-string (type NoneType)
    print(f"{self.rank} {self.suit}")
    # ✅
    return f"{self.rank} {self.suit}"
```

**`__eq__` bez sprawdzenia typu** — porównanie z innym typem kończy się wyjątkiem zamiast `False`:

```python
def __eq__(self, other):
    # ❌ card == 5 → AttributeError: 'int' object has no attribute 'rank'
    return self.rank == other.rank

def __eq__(self, other):
    if not isinstance(other, Card):
        # ✅ card == 5 → False
        return NotImplemented
    return self.rank == other.rank and self.suit == other.suit
```

**`return False` zamiast `NotImplemented` w `__lt__`** — porównanie z innym typem po cichu „działa”:

```python
if not isinstance(other, Card):
    # ❌ card < "as" zwraca False, zamiast zgłosić błąd
    return False
    # ✅ card < "as" → TypeError
    return NotImplemented
```

**`__repr__` bez `!r`** — napisy tracą cudzysłowy i repr przestaje wyglądać jak kod:

```python
f"Card({self.rank}, {self.suit})"       # ❌ Card(12, kier)
f"Card({self.rank!r}, {self.suit!r})"   # ✅ Card(12, 'kier')
```

**Obiekt z `__eq__` jako klucz słownika** — zdefiniowanie `__eq__` wyłącza domyślne haszowanie:

```python
# ❌ TypeError: cannot use 'Card' as a dict key (unhashable type: 'Card')
{Card(14, "pik"): 11}

# ✅ hash zgodny z __eq__: równe obiekty mają równe hashe
def __hash__(self):
    return hash((self.rank, self.suit))
```

W lekcji o `dataclasses` zobaczysz, jak dostać `__hash__` (i resztę metod z tej lekcji) prawie za darmo.

## Zadanie: playlista

Napisz dwie klasy.

**`Song(title, artist, seconds)`** — utwór z atrybutami `title`, `artist` i `seconds` (długość w sekundach)
oraz czterema metodami specjalnymi:

1. **`__repr__`** — wygląda jak kod, który tworzy obiekt (użyj `!r`):

   ```python
   print(repr(Song("Hey Jude", "The Beatles", 431)))
   # Song('Hey Jude', 'The Beatles', 431)
   print(repr(Song("Don't Stop Me Now", "Queen", 209)))
   # Song("Don't Stop Me Now", 'Queen', 209)
   ```

2. **`__str__`** — `wykonawca - tytuł (m:ss)`: `str(Song("Hey Jude", "The Beatles", 431))` →
   `"The Beatles - Hey Jude (7:11)"`. Sekundy zawsze dwiema cyframi: `65` → `1:05`, `9` → `0:09`,
   `600` → `10:00`.
3. **`__eq__`** — utwory są równe, gdy mają ten sam tytuł, wykonawcę i długość; `!=` ma działać odwrotnie.
   Dla obiektu, który nie jest `Song`, zwróć `NotImplemented` — wtedy `song == "Hey Jude"` da `False`.
4. **`__lt__`** — krótszy utwór jest „mniejszy”, a przy równej długości decyduje tytuł (alfabetycznie).
   Dzięki temu `sorted(songs)` ustawi utwory od najkrótszego, a `long_song > short_song` też zadziała.
   Dla obiektu, który nie jest `Song`, zwróć `NotImplemented` — wtedy `song < 5` zgłosi `TypeError`.

**`Playlist(name)`** — playlista z atrybutami `name` i `songs` (na początku pusta lista, osobna dla
każdej playlisty):

1. **`add(song)`** — dopisuje utwór na koniec listy; coś, co nie jest `Song` (np. sam tytuł albo `None`),
   → `TypeError`.
2. **`__len__`** — liczba utworów. Pusta playlista ma długość `0`, więc `bool(playlist)` to `False`.
3. **`longest()`** — zwraca najdłuższy utwór. Dla pustej playlisty → `ValueError`.
