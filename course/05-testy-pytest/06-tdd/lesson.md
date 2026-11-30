# TDD: najpierw test, potem kod

Do tej pory testy powstawały do gotowego kodu. **TDD** (ang. *test-driven development* —
programowanie sterowane testami) odwraca kolejność: najpierw piszesz test na zachowanie, którego
jeszcze nie ma, a dopiero potem kod, który ten test spełnia. Brzmi dziwnie, ale ma mocne strony:

- zanim napiszesz kod, musisz dokładnie wiedzieć, co ma robić — test to wymaganie zapisane w Pythonie;
- każda linijka kodu powstaje z konkretnego powodu, więc nic nie zostaje bez testu;
- pracujesz małymi krokami i zawsze wiesz, co jest następne;
- na końcu masz komplet testów, które chronią kod przed zepsuciem przy kolejnych zmianach.

## Cykl: czerwony → zielony → refaktoryzacja

TDD to powtarzanie trzech kroków:

1. **Czerwony** — napisz **jeden** test na następne drobne zachowanie i uruchom testy. Nowy test
   musi oblać. Jeśli przechodzi od razu, to albo zachowanie już działa, albo test niczego
   nie sprawdza.
2. **Zielony** — napisz **najprostszy** kod, który sprawi, że wszystkie testy przejdą. Nie
   dopisuj niczego na zapas: kod, którego nie wymaga żaden test, jest kodem bez testu.
3. **Refaktoryzacja** — testy świecą na zielono, więc możesz bezpiecznie posprzątać: usunąć
   powtórzenia, poprawić nazwy, uprościć logikę. Po każdej zmianie uruchom testy — mają zostać zielone.

Potem wracasz do kroku 1 z kolejnym zachowaniem.

## Przykład krok po kroku: liczby rzymskie

Cel: funkcja `to_roman(number)`, która zamienia liczbę na zapis rzymski (`4` → `"IV"`).
Zaczynamy od pustej funkcji:

```python
def to_roman(number):
    pass
```

**Cykl 1.** Najprostszy przypadek:

```python
def test_one_is_i():
    assert to_roman(1) == "I"
```

Czerwony: funkcja zwraca `None`. Najprostszy kod, który przechodzi test, to… stała:

```python
def to_roman(number):
    return "I"
```

To nie żart — tak wygląda mały krok. Stała pokazuje, że test działa, a na ogólniejszy kod
przyjdzie czas, gdy wymusi go kolejny test.

**Cykl 2.** Drugi przykład wymusza uogólnienie (tzw. *triangulacja*):

```python
def test_three_is_iii():
    assert to_roman(3) == "III"
```

Czerwony: zwraca `'I'`. Zielony:

```python
def to_roman(number):
    return "I" * number
```

**Cykle 3 i 4.** Test `to_roman(5) == "V"` oblewa (`'IIIII'`), więc dochodzi osobny przypadek
dla piątki. Test `to_roman(4) == "IV"` oblewa (`'IIII'`), więc dochodzi kolejny `if`:

```python
def to_roman(number):
    if number == 4:
        return "IV"
    if number >= 5:
        return "V" + "I" * (number - 5)
    return "I" * number
```

Historia cykli w skrócie:

| cykl | nowy test | czerwony, bo funkcja zwraca | zielony po zmianie |
|---|---|---|---|
| 1 | `to_roman(1) == "I"` | `None` | `return "I"` |
| 2 | `to_roman(3) == "III"` | `'I'` | `return "I" * number` |
| 3 | `to_roman(5) == "V"` | `'IIIII'` | osobny przypadek dla `>= 5` |
| 4 | `to_roman(4) == "IV"` | `'IIII'` | jeszcze jeden `if` |

**Refaktoryzacja.** Testy są zielone, ale kod zaczyna obrastać w wyjątki — każda kolejna liczba
dokładałaby `if`. Czas na porządki: wszystkie znaki trafiają do jednej tabeli, a pętla bierze
z niej po kolei największą wartość, która jeszcze się mieści:

```python
NUMERALS = [(10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]


def to_roman(number):
    result = ""
    for value, letters in NUMERALS:
        while number >= value:
            result += letters
            number -= value
    return result
```

Wszystkie cztery testy nadal przechodzą — refaktoryzacja niczego nie zepsuła. Co więcej,
od razu przechodzą też nowe testy: `9` → `"IX"`, `14` → `"XIV"`, `27` → `"XXVII"`. Tak pętla
liczy `to_roman(14)`:

| `value, letters` | `number` przed | dopisane | `result` | `number` po |
|---|---|---|---|---|
| `10, "X"` | 14 | `X` | `"X"` | 4 |
| `9, "IX"` | 4 | — | `"X"` | 4 |
| `5, "V"` | 4 | — | `"X"` | 4 |
| `4, "IV"` | 4 | `IV` | `"XIV"` | 0 |
| `1, "I"` | 0 | — | `"XIV"` | 0 |

## Jak stawiać kroki

- **Zacznij od najprostszego przypadku** — pusty napis, zero, jeden element.
- **Jeden test naraz.** Dziesięć czerwonych testów to dziesięć problemów jednocześnie.
- **Najpierw zobacz czerwień.** Test, który nigdy nie oblał, mógł niczego nie sprawdzać
  (np. brakuje mu przedrostka `test_` albo asercji).
- **Refaktoryzuj tylko na zielono** — wtedy testy pilnują, żeby porządki niczego nie zepsuły.
  Porządkować możesz też testy, np. połączyć podobne w jeden sparametryzowany.

## TDD w tej aplikacji

W tej lekcji piszesz w jednym pliku i implementację, i testy. Sprawdzarka uruchamia Twoje testy
na Twoim kodzie — gdy któryś oblewa, zobaczysz komunikat „Twoje testy oblewają Twój kod”.
To jest faza czerwona. Gdy znika, jesteś na zielono. Oprócz tego sprawdzarka ma własne, ukryte
testy implementacji (`test_implementation_...`) i — jak w poprzednich lekcjach — uruchamia Twoje
testy na zepsutych wersjach funkcji.

## Typowe błędy

**Wszystkie testy naraz, potem cały kod** — długo jest czerwono i nie wiadomo, który fragment
kodu psuje który test:

```python
# ❌ 8 nowych testów, a potem 30 linijek kodu za jednym zamachem
# ✅ jeden test → minimum kodu → zielono → następny test
```

**Kod na zapas** — obsługa przypadku, którego nie wymaga żaden test, zostaje bez testu:

```python
# ❌ test jest tylko na 1, a kod już obsługuje tysiące
def to_roman(number):
    if number >= 1000:
        ...

# ✅ tyle, ile wymaga ostatni test
def to_roman(number):
    return "I"
```

**Test, który przechodzi od razu** — jeśli nowy test nie oblał przed zmianą w kodzie, nie wiesz,
czy w ogóle coś sprawdza:

```python
# ❌ bez przedrostka test_ — pytest go nie uruchomi
def check_four():
    assert to_roman(4) == "IV"

# ✅ najpierw czerwony, potem zielony
def test_four_is_iv():
    assert to_roman(4) == "IV"
```

**Refaktoryzacja na czerwono** — gdy coś przestanie działać, nie wiadomo, czy przez porządki,
czy przez nowy test. Najpierw doprowadź testy do zieleni, dopiero potem sprzątaj.

**Pominięta refaktoryzacja** — kod z samych dopisanych `if`-ów (jak po cyklu 4) działa dla
przetestowanych liczb, ale każda kolejna wymaga nowego wyjątku. Zielone testy to sygnał, że można
bezpiecznie uprościć.

## Zadanie

Napisz metodą TDD funkcję **`sum_numbers(text)`** — kalkulator, który dodaje liczby zapisane
w napisie — oraz jej testy, w tym samym pliku. Testy wywołują `sum_numbers` bezpośrednio
(bez importu). Wymagania wprowadzaj po kolei, każde zaczynając od testu:

1. Pusty napis (albo napis z samych białych znaków) → `0`.
2. Jedna liczba: `"7"` → `7`.
3. Liczby rozdzielone przecinkami, dowolnie wiele: `"1,2"` → `3`, `"1,2,3,4,5"` → `15`.
   Spacje wokół liczb są dozwolone: `" 4 , 5 "` → `9`.
4. Nowa linia też rozdziela liczby: `"1\n2,3"` → `6`.
5. Liczby większe niż 1000 są pomijane: `"2,1001"` → `2`. Liczba 1000 jeszcze się liczy.
6. Liczby ujemne → `ValueError` z komunikatem, który wymienia **wszystkie** ujemne liczby w kolejności
   z napisu, rozdzielone przecinkiem i spacją: `sum_numbers("-1,2,-5")` → `ValueError("liczby ujemne
   są niedozwolone: -1, -5")`.
7. Fragment, który nie jest liczbą całkowitą (np. `"1,,2"` albo `"a"`), → `ValueError`
   (wystarczy ten zgłaszany przez `int()`).
8. `text`, który nie jest napisem (np. `None`, `12`) → `TypeError`.

Napisz **co najmniej 6 testów**. Lekcja jest zaliczona, gdy:

- implementacja przechodzi ukryte testy sprawdzarki,
- Twoje testy przechodzą na Twoim kodzie i na poprawnej implementacji,
- Twoje testy wyłapują każdą z zepsutych implementacji.
