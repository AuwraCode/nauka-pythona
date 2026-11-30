# Pierwsze testy

Do tej pory to testy sprawdzały Twój kod. W tym module role się odwracają: **Ty piszesz testy**,
a sprawdzarka ocenia, czy są dobre. Test to zwykła funkcja, która wywołuje kod i sprawdza wynik.
Raz napisany sprawdza program w ułamku sekundy — po każdej zmianie, także za pół roku, gdy nikt
już nie pamięta, dlaczego kod wygląda tak, a nie inaczej.

## `assert` — sprawdź, że warunek jest prawdziwy

Instrukcja `assert` sprawdza warunek. Gdy jest prawdziwy, nic się nie dzieje; gdy jest fałszywy,
Python zgłasza `AssertionError`. Po przecinku możesz dopisać komunikat:

```python
assert 2 + 2 == 4  # prawda — program idzie dalej
assert 2 + 2 == 5  # AssertionError
assert 2 + 2 == 5, "matematyka się zepsuła"
# AssertionError: matematyka się zepsuła
```

## Pierwszy test w pytest

Weźmy funkcję ze sklepu internetowego, zapisaną w pliku `shop.py`:

```python
def shipping_cost(order_total):
    """Koszt dostawy w zł: 15 zł, a od 100 zł zamówienia — za darmo."""
    if order_total >= 100:
        return 0
    return 15
```

Testy piszesz w osobnym pliku, np. `test_shop.py`:

```python
from shop import shipping_cost


def test_small_order_pays_for_shipping():
    assert shipping_cost(40) == 15


def test_big_order_ships_for_free():
    assert shipping_cost(250) == 0
```

pytest sam znajduje testy po nazwach: przegląda pliki `test_*.py` i uruchamia w nich funkcje,
których nazwa zaczyna się od `test_`. Nie musisz ich nigdzie wywoływać ani rejestrować.
W terminalu, w folderze projektu:

```
$ uv run pytest -v
test_shop.py::test_small_order_pays_for_shipping PASSED          [ 50%]
test_shop.py::test_big_order_ships_for_free PASSED               [100%]

========================== 2 passed in 0.00s ===========================
```

| polecenie | co robi |
|---|---|
| `uv run pytest` | uruchamia wszystkie testy: zaliczony to kropka `.`, oblany — litera `F` |
| `uv run pytest -v` | wypisuje nazwę i wynik każdego testu |
| `uv run pytest -k free` | uruchamia tylko testy, które mają w nazwie „free” |
| `uv run pytest -x` | zatrzymuje się na pierwszym oblanym teście |

W tej aplikacji robi to za Ciebie przycisk „Uruchom testy”.

## Gdy test oblewa — jak czytać wynik

Ktoś „poprawia” funkcję i zmienia `>=` na `>`. Oba testy dalej przechodzą — żaden nie sprawdza
zamówienia za dokładnie 100 zł. Dopisz taki test:

```python
def test_order_of_exactly_100_ships_for_free():
    assert shipping_cost(100) == 0
```

Teraz pytest wyłapuje zmianę i pokazuje, która asercja oblała i co porównał
(`uv run pytest -q`, początek wyniku):

```
..F                                                              [100%]
=============================== FAILURES ===============================
_______________ test_order_of_exactly_100_ships_for_free _______________

    def test_order_of_exactly_100_ships_for_free():
>       assert shipping_cost(100) == 0
E       assert 15 == 0
E        +  where 15 = shipping_cost(100)

test_shop.py:13: AssertionError
```

Czytaj to tak: w linii 13 pliku `test_shop.py` wywołanie `shipping_cost(100)` zwróciło `15`,
a test oczekiwał `0`. Zwykły Python pokazałby tylko gołe `AssertionError` — pytest przepisuje
asercje w plikach z testami tak, żeby było widać obie strony porównania. Dlatego wystarcza mu
zwykłe `assert`, bez specjalnych metod w rodzaju `assertEqual`.

Zwróć uwagę: dwa stare testy nie zauważyły błędu. Wyłapał go dopiero test **na granicy**,
czyli dokładnie tam, gdzie reguła się przełącza.

## Anatomia testu: przygotuj, wykonaj, sprawdź

Dłuższy test ma zwykle trzy części (ang. *Arrange, Act, Assert*):

```python
def test_order_of_exactly_100_ships_for_free():
    # przygotuj dane
    order_total = 100
    # wykonaj: wywołaj testowaną funkcję
    cost = shipping_cost(order_total)
    # sprawdź wynik
    assert cost == 0
```

## Nazwa testu to zdanie

Gdy test oblewa, jego nazwę widzisz jako pierwszą. Dobra nazwa mówi, **co** przestało działać,
zanim zajrzysz do kodu — czyta się jak zdanie: „zamówienie za dokładnie 100 zł ma darmową dostawę”.

| ❌ słaba nazwa | ✅ dobra nazwa |
|---|---|
| `test_1` | `test_small_order_pays_for_shipping` |
| `test_shipping` | `test_order_of_exactly_100_ships_for_free` |

Długie nazwy nie przeszkadzają: nikt ich nie wpisuje, za to każdy je czyta.

## Co sprawdza dobry test

Dobierając przypadki, przejdź po kolei:

1. **Typowy przypadek** — zwykłe dane, dla których funkcja w ogóle powstała.
2. **Każdą regułę osobno** — tu są dwie: „płacisz za dostawę” i „od 100 zł dostawa jest darmowa”.
3. **Granice** — miejsce, w którym reguła się przełącza. Tam mieszka najwięcej błędów
   (`>` zamiast `>=`, `range(n)` zamiast `range(n + 1)`).
4. **Dokładny wynik** — `== 0`, a nie „cokolwiek, co wygląda dobrze”.

Dla `shipping_cost` daje to taką tabelkę — każdy wiersz to osobny test:

| przypadek | `order_total` | oczekiwany wynik |
|---|---|---|
| typowe małe zamówienie | `40` | `15` |
| tuż poniżej granicy | `99.99` | `15` |
| dokładnie na granicy | `100` | `0` |
| duże zamówienie | `250` | `0` |

Funkcje zwracające `True` / `False` sprawdzaj przez `is True` / `is False`. Samo
`assert wynik` przepuści każdą „prawdziwą” wartość — także `1`, `"tak"` albo niepustą listę:

```python
def is_weekend(day):
    return day in ("sobota", "niedziela")


# przechodzi — ale przeszłoby też dla wyniku "tak"
assert is_weekend("sobota")
# przechodzi tylko dla prawdziwego True
assert is_weekend("sobota") is True
assert is_weekend("poniedziałek") is False
```

Każdy test przygotowuje własne dane i nie zależy od innych testów ani od kolejności, w jakiej
pytest je uruchomi.

## Jak działa sprawdzarka w tym module

W edytorze piszesz plik z testami. Testowany kod leży w module `target` — importujesz z niego
funkcje, ale ich kodu nie widzisz. Testujesz więc według opisu w zadaniu, tak jak testuje się
cudzy kod albo kod, który dopiero powstanie.

Po kliknięciu „Uruchom testy” sprawdzarka uruchamia Twoje testy kilka razy:

1. **na poprawnej implementacji** — wszystkie muszą przejść. Oblany test znaczy, że w teście
   jest zła wartość oczekiwana; komunikat pokaże jego nazwę i przycisk do właściwej linii;
2. **na kilku zepsutych wersjach** — każda różni się od poprawnej jednym, realistycznym błędem.
   Każdą musi oblać co najmniej jeden Twój test. Komunikat „Żaden Twój test nie oblał…”
   opisuje błąd, którego jeszcze nie łapiesz.

Celowe psucie kodu, żeby sprawdzić, czy testy to zauważą, to **testowanie mutacyjne**
(ang. *mutation testing*). W prawdziwych projektach robią to automatycznie narzędzia takie
jak `mutmut`.

## Typowe błędy

**Test bez asercji** — wywołuje funkcję, ale niczego nie sprawdza, więc przechodzi zawsze:

```python
def test_big_order_ships_for_free():
    shipping_cost(250)                # ❌ wynik nigdzie nie trafia
    assert shipping_cost(250) == 0    # ✅
```

**Nazwa bez przedrostka `test_`** — pytest takiej funkcji nie uruchomi i nawet o tym nie wspomni:

```python
def check_free_shipping():            # ❌ pytest jej nie widzi
    assert shipping_cost(250) == 0


def test_free_shipping():             # ✅
    assert shipping_cost(250) == 0
```

**Nawiasy wokół asercji z komunikatem** — powstaje krotka, a niepusta krotka jest zawsze prawdziwa.
pytest ostrzega wtedy: `assertion is always true, perhaps remove parentheses?`

```python
# ❌ przechodzi zawsze
assert (shipping_cost(100) == 0, "od 100 zł za darmo")
# ✅
assert shipping_cost(100) == 0, "od 100 zł za darmo"
```

**Wynik oczekiwany liczony tym samym kodem** — test powtarza logikę funkcji, więc powtarza
też jej błędy. Wartość oczekiwaną bierz z opisu wymagań:

```python
order_total = 100
# ❌ kopia logiki z błędem
assert shipping_cost(order_total) == (0 if order_total > 100 else 15)
# ✅ z wymagań
assert shipping_cost(order_total) == 0
```

**Kilka zachowań w jednym teście** — pierwsza oblana asercja kończy test, więc o kolejnych
problemach się nie dowiesz:

```python
# ❌ dwa zachowania naraz
def test_shipping():
    assert shipping_cost(40) == 15
    assert shipping_cost(100) == 0


# ✅ osobne testy, osobne wyniki
def test_small_order_pays_for_shipping():
    assert shipping_cost(40) == 15


def test_order_of_exactly_100_ships_for_free():
    assert shipping_cost(100) == 0
```

## Zadanie

Napisz testy dwóch funkcji kalendarza. Zaimportuj je na początku pliku:

```python
from target import days_in_month, is_leap_year
```

1. **`is_leap_year(year)`** — zwraca `True`, jeśli rok jest przestępny, a w przeciwnym razie `False`.
   Reguły kalendarza gregoriańskiego:
   - rok podzielny przez 4 jest przestępny (2024),
   - **ale** rok podzielny przez 100 nie jest przestępny (1900),
   - **chyba że** dzieli się też przez 400 — wtedy jest przestępny (2000).

   Pozostałe lata nie są przestępne (2023).
2. **`days_in_month(year, month)`** — zwraca liczbę dni w miesiącu `month` (od 1 do 12) roku `year`:
   luty ma 29 dni w roku przestępnym i 28 w pozostałych; kwiecień, czerwiec, wrzesień i listopad
   mają po 30 dni, a pozostałe miesiące — po 31. Dla miesiąca spoza zakresu 1–12 funkcja zgłasza
   `ValueError` — tego jeszcze nie testuj, wyjątkami w testach zajmuje się lekcja 03.

Napisz **co najmniej 5 testów** (funkcji `test_...`), z których każdy sprawdza jedną regułę.
Lekcja jest zaliczona, gdy Twoje testy przechodzą na poprawnej implementacji i wyłapują każdą
z zepsutych.
