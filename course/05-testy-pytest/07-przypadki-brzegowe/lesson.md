# Przypadki brzegowe

Typowe dane działają prawie zawsze — autor kodu sprawdził je, pisząc go. Błędy chowają się
na krańcach: w pustym napisie, w zerze, w ostatnim elemencie, w wartości dokładnie na granicy,
w polskiej literze, w liczbie z dwudziestoma cyframi, w `True` podanym tam, gdzie miała być
liczba. Dobry tester nie czeka, aż przypadek brzegowy sam się znajdzie — szuka go systematycznie.

## Klasy i granice — przypomnienie z lekcji 02

Weźmy cenę biletu (plik `tickets.py`):

```python
def ticket_price(age):
    """Cena biletu w zł: do 6 lat za darmo,
    7–17 lat i od 65 lat ulgowy, pozostali normalny.
    """
    if isinstance(age, bool) or not isinstance(age, int):
        raise TypeError("wiek musi być liczbą całkowitą")
    if age < 0:
        raise ValueError("wiek nie może być ujemny")
    if age <= 6:
        return 0
    if age <= 17 or age >= 65:
        return 10
    return 20
```

Krok 1 — podziel dane na **klasy**, w których funkcja zachowuje się tak samo. Krok 2 — wypisz
**granice** między klasami i weź wartości po obu stronach każdej z nich. Krok 3 — dopisz dane,
które mają zostać odrzucone:

| klasa | przedstawiciel | wartości graniczne |
|---|---|---|
| 0–6 lat → 0 zł | `3` | `0`, `6` |
| 7–17 lat → 10 zł | `12` | `7`, `17` |
| 18–64 lata → 20 zł | `40` | `18`, `64` |
| od 65 lat → 10 zł | `80` | `65` |
| wiek ujemny → `ValueError` | `-5` | `-1` |
| nie liczba całkowita → `TypeError` | `"12"`, `12.5`, `None` | `True` |

Z takiej tabelki prawie wprost powstają testy:

```python
@pytest.mark.parametrize(
    ("age", "expected"),
    [
        (0, 0),     # najmłodszy możliwy
        (6, 0),     # ostatni rok za darmo
        (7, 10),    # pierwszy ulgowy
        (17, 10),   # ostatni ulgowy przed dorosłością
        (18, 20),   # pierwszy normalny
        (64, 20),   # ostatni normalny
        (65, 10),   # pierwszy ulgowy seniora
        (120, 10),  # bardzo duża, ale możliwa wartość
    ],
)
def test_ticket_price(age, expected):
    assert ticket_price(age) == expected


@pytest.mark.parametrize("age", ["12", 12.5, None, True])
def test_age_must_be_an_integer(age):
    with pytest.raises(TypeError):
        ticket_price(age)
```

## Ściąga: gdzie szukać przypadków brzegowych

Przejdź po kolei po kategoriach i przy każdej zapytaj: „co tu może pójść nie tak?”.

| kategoria | co sprawdzić |
|---|---|
| **nic** | `""`, `[]`, `0`, napis z samych spacji |
| **jeden** | jeden element, jedna litera, jedna cyfra |
| **granice** | wartość na granicy i tuż obok niej (`999` / `1000`), pierwszy i ostatni element |
| **znak** | liczby ujemne, zero, liczby ujemne różnej długości |
| **wielkość** | ogromne liczby, długie napisy, wiele elementów |
| **typy** | `None`, `float` zamiast `int`, napis z cyframi, `True` / `False` |
| **tekst** | wiele spacji pod rząd, tabulatory, wielkość liter, polskie litery, łączniki |
| **kolekcje** | powtórzenia, zła kolejność, czy funkcja nie zmienia danych wejściowych |

Kilka faktów o Pythonie, przez które te kategorie są tak ważne:

```python
# typy: bool to podklasa int
isinstance(True, int)          # True
True + True                    # 2

# wielkość: float ma ograniczoną precyzję, a int — nie
float(2**53 + 1) == 2**53      # True — float zgubił jedynkę
int(float(10**18 + 1))
# 1000000000000000000 — ostatnia cyfra przepadła
10**30 + 1
# 1000000000000000000000000000001 — int jest dokładny
0.1 + 0.2 == 0.3
# False (0.30000000000000004) — w testach pytest.approx

# tekst: split(" ") a split()
"ala  ma kota".split(" ")
# ['ala', '', 'ma', 'kota'] — pusty napis między spacjami
"ala  ma kota".split()
# ['ala', 'ma', 'kota'] — dowolne białe znaki
"".split(" ")
# [''] — lista z jednym pustym napisem, a nie pusta lista

# tekst: Unicode
"ł".upper()                    # 'Ł'
"ß".upper()
# 'SS' — wielka litera może mieć inną długość!
"żółw".encode("ascii", "ignore")
# b'w' — „uproszczenie” do ASCII gubi polskie litery
```

### Pułapka okrągłych liczb

Duże wartości trzeba wybierać z głową. `10**21` jest „okrągłe” także dla floata —
`float(10**21) == 10**21` daje `True` — więc test z taką liczbą nie wykryje kodu, który
po cichu liczy na floatach. Bierz liczby, w których **liczy się każda cyfra**: `10**18 + 1`
albo `12345678901234567890`.

## Jak to robić w praktyce

1. Przeczytaj specyfikację i dla każdego parametru wypisz klasy i granice.
2. Przejdź po ściądze — każdy pomysł na błąd zapisz jako wiersz w `parametrize`.
3. Przy każdym wierszu dopisz komentarz, **co** ten przypadek sprawdza. Gdy dwa wiersze mają
   ten sam komentarz, jeden z nich jest zbędny; gdy jakiejś kategorii brakuje — dopisz ją.
4. Spójrz na funkcję oczami autora zepsutej wersji: jak można ją napisać na szybko i o czym łatwo
   przy tym zapomnieć?

## Typowe błędy

**Same typowe dane** — przechodzą też w wersjach z błędami na krańcach:

```python
# ❌ po jednym przedstawicielu, zero granic
[(12, 10), (40, 20), (80, 10)]
# ✅ obie strony każdej granicy
[(6, 0), (7, 10), (17, 10), (18, 20), (64, 20), (65, 10)]
```

**Granica sprawdzona tylko z jednej strony** — `age <= 6` i `age < 6` dają ten sam wynik dla 5:

```python
# ❌ nie dotyka granicy 6 / 7
[(5, 0), (8, 10)]
# ✅ ostatnia wartość jednej klasy i pierwsza następnej
[(6, 0), (7, 10)]
```

**Zapomniany `bool`** — `isinstance(True, int)` to `True`, więc kod bez osobnego sprawdzenia
przyjmie `True` jak liczbę 1:

```python
# ❌ True przejdzie niezauważone
@pytest.mark.parametrize("age", ["12", None])
# ✅
@pytest.mark.parametrize("age", ["12", None, True])
```

**Okrągłe ogromne liczby** — ukrywają błędy precyzji floatów:

```python
(10**21, ...)          # ❌ dokładnie reprezentowalne także jako float
(10**21 + 1, ...)      # ✅ ostatnia cyfra zdradzi obliczenia na floatach
```

**Tekst tylko z pojedynczymi spacjami** — kod oparty na `split(" ")` działa na „ala ma kota”,
a wywraca się na nadmiarowych spacjach:

```python
# ❌ tylko „ładny” tekst
[("ala ma kota", 3)]
# ✅ spacje na brzegach, kilka pod rząd, pusto
[("ala ma kota", 3), ("  ala   ma kota ", 3), ("", 0)]
```

## Zadanie

Napisz testy dwóch funkcji. Zaimportuj je na początku pliku:
`from target import format_thousands, initials`.

1. **`format_thousands(n)`** — zwraca liczbę całkowitą `n` jako napis z cyframi pogrupowanymi
   po trzy (licząc od prawej) i rozdzielonymi spacją: `1234567` → `"1 234 567"`. Liczby ujemne
   mają minus na początku, przyklejony do pierwszej cyfry: `-1234` → `"-1 234"`. Liczby mniejsze
   niż 1000 (co do wartości bezwzględnej) nie mają spacji. Funkcja działa dla dowolnie dużych liczb
   i każda cyfra wyniku musi się zgadzać. Dla `n`, które nie jest liczbą całkowitą (`float`,
   napis, `None`, a także `True` i `False`), zgłasza `TypeError`.
2. **`initials(full_name)`** — zwraca inicjały: pierwszą literę każdego słowa, zamienioną na wielką:
   `"jan kowalski"` → `"JK"`. Słowa rozdzielają białe znaki (dowolnie wiele spacji, tabulatory)
   oraz łączniki: `"Maria Skłodowska-Curie"` → `"MSC"`. Polskie litery są zwykłymi literami.
   Pusty napis albo napis z samych białych znaków daje `""`. Dla `full_name`, które nie jest
   napisem, funkcja zgłasza `TypeError`.

Napisz **co najmniej 12 przypadków testowych** (każdy wiersz `parametrize` liczy się osobno).
Każda zepsuta wersja tych funkcji dobrze radzi sobie z typowymi danymi i myli się tylko
na jednym przypadku brzegowym — znajdź je wszystkie. Lekcja jest zaliczona, gdy testy przechodzą
na poprawnej implementacji i wyłapują każdą z zepsutych.
