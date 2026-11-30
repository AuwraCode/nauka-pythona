# Walidacja danych

Dane z formularzy, plików i zapytań HTTP przychodzą spoza programu — mogą mieć zły typ, brakujące
pola, nadmiarowe spacje albo zupełnie przypadkową treść. **Walidacja** to sprawdzenie ich na wejściu,
zanim trafią dalej. Dzięki niej reszta kodu może danym ufać, a użytkownik dostaje komunikat, z którego
wie, co poprawić.

## Dobry komunikat błędu

Komunikat odpowiada na trzy pytania: **które pole**, **co jest nie tak** i **co przyszło**:

| ❌ słaby komunikat | ✅ dobry komunikat |
|---|---|
| `błąd` | `quantity: oczekiwano liczby całkowitej, otrzymano str` |
| `zła wartość` | `quantity: musi być w zakresie od 1 do 99, otrzymano 150` |
| `niepoprawny kod` | `postal_code: oczekiwano formatu 00-000, otrzymano '00950'` |

Wartość wstawiaj przez `!r` — wtedy widać cudzysłowy, a więc także pusty napis i spacje:

```python
value = "  "
f"otrzymano {value}"     # 'otrzymano   ' — nie widać, co przyszło
f"otrzymano {value!r}"   # "otrzymano '  '" — od razu widać dwie spacje
```

## Walidator: sprawdź, oczyść, zwróć — krok po kroku

Dobry walidator nie odpowiada tylko „tak” albo „nie”. Przyjmuje surową wartość, normalizuje ją
(np. usuwa spacje z brzegów), sprawdza reguły po kolei i **zwraca oczyszczoną wartość** — albo zgłasza
wyjątek z czytelnym komunikatem:

```python
def validate_postal_code(value):
    if not isinstance(value, str):
        raise TypeError(
            f"postal_code: oczekiwano napisu, "
            f"otrzymano {type(value).__name__}"
        )
    code = value.strip()
    if (len(code) != 6 or code[2] != "-"
            or not (code[:2] + code[3:]).isdigit()):
        raise ValueError(
            f"postal_code: oczekiwano formatu 00-000, "
            f"otrzymano {code!r}"
        )
    return code

validate_postal_code(" 00-950 ")
# '00-950'
validate_postal_code("00950")
# ValueError: postal_code: oczekiwano formatu 00-000, otrzymano '00950'
validate_postal_code(950)
# TypeError: postal_code: oczekiwano napisu, otrzymano int
```

Tak przebiega `validate_postal_code(" 00-950 ")`:

| krok | wartość | wynik |
|---|---|---|
| typ | `' 00-950 '` | `str` — dalej |
| `strip()` | `'00-950'` | |
| długość | `6` | dalej |
| znak `code[2]` | `'-'` | dalej |
| cyfry `code[:2] + code[3:]` | `'00950'` | `isdigit()` → `True` |
| wynik | `'00-950'` | zwrócony już bez spacji |

Trzy zasady:

1. **Najpierw typ, potem wartość** — `TypeError` dla złego typu, `ValueError` dla złej wartości.
   Pamiętaj, że `isinstance(True, int)` to `True`.
2. **Najpierw normalizacja, potem reguły** — `" 00-950 "` to poprawny kod z nadmiarowymi spacjami.
3. **Po pierwszej niespełnionej regule od razu zgłoś błąd** — kolejne reguły mogą zakładać,
   że wcześniejsze są spełnione (np. `code[2]` jest bezpieczne dopiero, gdy wiadomo, że długość to 6).

## Liczby z formularza

Formularze przysyłają wszystko jako napisy, więc walidator liczby często przyjmuje i liczbę, i napis
z liczbą. Błąd techniczny z `float()` czy `int()` warto zamienić na własny, czytelny komunikat —
przez `raise ... from` z poprzedniej lekcji:

```python
def validate_price(value):
    if isinstance(value, str):
        try:
            value = float(value.replace(",", "."))
        except ValueError as error:
            raise ValueError(
                f"price: oczekiwano liczby, otrzymano {value!r}"
            ) from error
    elif isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(
            f"price: oczekiwano liczby, "
            f"otrzymano {type(value).__name__}"
        )
    if value <= 0:
        raise ValueError(
            f"price: musi być większa od zera, otrzymano {value}"
        )
    return value

validate_price("12,50")
# 12.5
validate_price("dużo")
# ValueError: price: oczekiwano liczby, otrzymano 'dużo'
validate_price(None)
# TypeError: price: oczekiwano liczby, otrzymano NoneType
validate_price(0)
# ValueError: price: musi być większa od zera, otrzymano 0
```

Użytkownik zobaczy `price: oczekiwano liczby, otrzymano 'dużo'` zamiast technicznego
`could not convert string to float: 'dużo'`, a oryginalny błąd i tak zostaje w `__cause__`.

## Walidatory jako dane

Walidatory to zwykłe funkcje, więc — jak w lekcji o funkcjach jako obiektach — można je trzymać
w słowniku. Cały formularz opisuje wtedy jedna struktura, a dodanie pola to jedna nowa linijka:

```python
PRODUCT_FIELDS = {
    "price": validate_price,
    "postal_code": validate_postal_code,
}
```

Taki słownik to także **lista dozwolonych pól**. Pola spoza niej warto odrzucać — inaczej ktoś mógłby
dopisać do formularza np. `"is_admin": True` i liczyć, że program bez sprawdzenia zapisze je dalej.

## Wszystkie błędy naraz — krok po kroku

Formularz, który pokazuje tylko pierwszy błąd, zmusza do poprawiania pola po polu. Lepiej zebrać
wszystkie problemy i zgłosić je razem, jednym wyjątkiem:

```python
class FormError(ValueError):
    """Formularz zawiera błędy."""

def validate_prices(values):
    errors = []
    prices = []
    for index, value in enumerate(values):
        try:
            prices.append(validate_price(value))
        except (TypeError, ValueError) as error:
            errors.append(f"pozycja {index}: {error}")
    if errors:
        raise FormError("; ".join(errors))
    return prices

validate_prices(["12,50", 3])           # [12.5, 3]
validate_prices(["12,50", "dużo", 0])
# FormError: pozycja 1: price: oczekiwano liczby, otrzymano 'dużo';
#            pozycja 2: price: musi być większa od zera, otrzymano 0
```

| `index` | `value` | `validate_price(value)` | `errors` po obrocie |
|---|---|---|---|
| 0 | `"12,50"` | `12.5` | `[]` |
| 1 | `"dużo"` | `ValueError` | `["pozycja 1: price: oczekiwano liczby, otrzymano 'dużo'"]` |
| 2 | `0` | `ValueError` | dochodzi `"pozycja 2: price: musi być większa od zera, otrzymano 0"` |

Pętla nie kończy się na pierwszym błędzie — `except` zapisuje komunikat i przechodzi do kolejnej
pozycji. Dopiero po pętli, jeśli coś się nazbierało, poleci jeden `FormError` ze wszystkimi komunikatami.
Na tej granicy łapiemy i `TypeError`, i `ValueError`, bo dla użytkownika formularza oba znaczą to samo:
„popraw to pole”. Dzięki dziedziczeniu po `ValueError` kod, który łapie `ValueError`, złapie też `FormError`.

## Typowe błędy

**Komunikat bez kontekstu** — nie wiadomo, które pole ani co przyszło:

```python
# ❌
raise ValueError("zła wartość")
# ✅
raise ValueError(
    f"quantity: musi być w zakresie od 1 do 99, otrzymano {quantity}"
)
```

**Reguły przed normalizacją** — poprawna wartość z nadmiarowymi spacjami zostaje odrzucona:

```python
# ❌ " 00-950 " ma 8 znaków — odrzucony, choć to dobry kod
if len(value) != 6:
    raise ValueError(...)

# ✅ najpierw oczyść, potem sprawdzaj
code = value.strip()
if len(code) != 6:
    raise ValueError(...)
```

**Techniczny komunikat dla użytkownika** — błąd z `int()` nie mówi, które pole jest złe:

```python
# ❌ ValueError: invalid literal for int() with base 10: 'dziesięć'
quantity = int(value)

# ✅ własny komunikat, a przyczyna zostaje w __cause__
try:
    quantity = int(value)
except ValueError as error:
    raise ValueError(
        f"quantity: oczekiwano liczby całkowitej, otrzymano {value!r}"
    ) from error
```

**Zapomniany `bool`** — `True` przechodzi jako liczba 1:

```python
# ❌ True przejdzie jako 1
if not isinstance(value, int):
    raise TypeError(...)

# ✅
if isinstance(value, bool) or not isinstance(value, int):
    raise TypeError(...)
```

**Walidator, który zwraca tylko `True`/`False`** — wywołujący dalej pracuje na nieoczyszczonej wartości:

```python
def is_valid_code(value):
    # ❌ zwraca True, a do bazy trafi " 00-950 " ze spacjami
    return len(value.strip()) == 6

def validate_code(value):
    code = value.strip()
    if len(code) != 6:
        raise ValueError(
            f"postal_code: oczekiwano 6 znaków, otrzymano {code!r}"
        )
    # ✅ dalej idzie już oczyszczone "00-950"
    return code
```

## Zadanie: formularz rejestracji

Napisz trzy walidatory pól i funkcję sprawdzającą cały formularz. Każdy walidator przyjmuje surową
wartość, normalizuje ją, sprawdza reguły **w podanej kolejności** (po pierwszej niespełnionej od razu
zgłasza błąd) i zwraca oczyszczoną wartość. Komunikaty muszą być dokładnie takie jak w tabelach —
`<typ>` to nazwa typu, np. `int` albo `NoneType` (`type(value).__name__`).

1. **`validate_username(value)`** — zwraca nazwę bez spacji na brzegach i małymi literami:
   `validate_username("  Ala_Kot ")` → `"ala_kot"`. Reguły sprawdzaj na nazwie już po normalizacji
   i taką nazwę wstawiaj do komunikatów:

   | reguła | wyjątek | komunikat (przykład) |
   |---|---|---|
   | `value` jest napisem | `TypeError` | `username: oczekiwano napisu, otrzymano <typ>` |
   | długość od 3 do 20 znaków | `ValueError` | `username: długość musi wynosić od 3 do 20 znaków, otrzymano 2` |
   | pierwszy znak to litera a–z | `ValueError` | `username: musi zaczynać się od litery a-z, otrzymano '1abc'` |
   | każdy znak to litera a–z, cyfra albo `_` | `ValueError` | `username: dozwolone są tylko litery a-z, cyfry i _, otrzymano 'ala-kot'` |

   W komunikacie o długości podaj liczbę znaków po normalizacji (`"   "` → `otrzymano 0`).
   Litery to tylko angielskie a–z — `"łukasz"` nie zaczyna się od dozwolonej litery
   (przyda się `string.ascii_lowercase` i stała `USERNAME_CHARS` z kodu startowego).
2. **`validate_email(value)`** — zwraca adres bez spacji na brzegach i małymi literami:
   `validate_email("  Ala.Nowak@Firma.PL ")` → `"ala.nowak@firma.pl"`. To uproszczona walidacja —
   wystarczą dwie reguły (adres po normalizacji wstaw do komunikatu przez `!r`):

   | reguła | wyjątek | komunikat (przykład) |
   |---|---|---|
   | `value` jest napisem | `TypeError` | `email: oczekiwano napisu, otrzymano <typ>` |
   | dokładnie jeden znak `@` i niepusty tekst przed nim i po nim | `ValueError` | `email: oczekiwano adresu w postaci nazwa@domena, otrzymano 'ala.example.com'` |
   | domena (część po `@`) zawiera kropkę, ale nie zaczyna się ani nie kończy kropką | `ValueError` | `email: domena musi zawierać kropkę, ale nie na brzegu, otrzymano 'ala@example'` |

3. **`validate_age(value)`** — zwraca wiek jako `int`. Przyjmuje liczbę całkowitą albo napis z liczbą
   całkowitą, bo formularze przysyłają napisy: `validate_age("42")` → `42`, `validate_age(" 18 ")` → `18`.

   | reguła | wyjątek | komunikat (przykład) |
   |---|---|---|
   | `value` to `int` (nie `bool`) albo `str` | `TypeError` | `age: oczekiwano liczby całkowitej, otrzymano <typ>` |
   | napis da się zamienić przez `int()` | `ValueError` | `age: oczekiwano liczby całkowitej, otrzymano 'abc'` |
   | wiek od 13 do 120 włącznie | `ValueError` | `age: musi być w zakresie od 13 do 120, otrzymano 7` |

   Napis, którego nie da się zamienić (np. `"abc"`, `""`, `"4.5"`), zgłoś przez `raise ... from` —
   przyczyną ma być `ValueError` z `int()`. W komunikacie o zakresie podaj wiek już jako liczbę
   (`"7"` → `otrzymano 7`, `"-3"` → `otrzymano -3`).
4. **`validate_registration(data)`** — sprawdza cały formularz (słownik) i zwraca **nowy** słownik
   z oczyszczonymi wartościami pól `username`, `email` i `age`:
   `validate_registration({"username": " Ala_Kot ", "email": "ALA@EXAMPLE.COM", "age": "42"})` →
   `{"username": "ala_kot", "email": "ala@example.com", "age": 42}`. Słownik `data` się nie zmienia.
   - Pola sprawdzaj w kolejności: `username`, `email`, `age`. Brakujące pole daje błąd
     `<pole>: pole jest wymagane`, a błąd walidatora pola (`TypeError` albo `ValueError`) — jego komunikat.
   - Potem nieznane pola, w kolejności z `data`: `<pole>: nieznane pole`, np. `admin: nieznane pole`.
   - Jeśli jest choć jeden błąd, zgłoś **jeden** `ValidationError` (klasa jest w kodzie startowym
     i dziedziczy po `ValueError`), którego komunikat to wszystkie błędy połączone `"; "`, np.
     `username: pole jest wymagane; age: pole jest wymagane`.
   - `data`, który nie jest słownikiem (np. `None`, lista, napis) → zwykły `TypeError` z komunikatem
     `data: oczekiwano słownika, otrzymano <typ>`.
