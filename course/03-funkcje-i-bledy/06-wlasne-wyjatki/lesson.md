# Własne wyjątki

Wbudowane wyjątki opisują problemy techniczne: zły typ, brak klucza, dzielenie przez zero. W prawdziwym
programie część błędów to jednak sytuacje z dziedziny, którą program się zajmuje: „brak towaru”,
„płatność odrzucona”, „za mało środków”. Dla nich warto utworzyć własne typy wyjątków.

## Po co własny typ

```python
def reserve(stock, product, quantity):
    if quantity > stock.get(product, 0):
        raise ValueError("za mało towaru")
    ...
```

Kod, który łapie `ValueError`, nie odróżni „za mało towaru” od „ilość to nie liczba” — chyba że zacznie
czytać treść komunikatów, a te łatwo zmienić. Własny typ wyjątku mówi, co się stało, samą nazwą,
i można go złapać osobno.

## Minimalna klasa wyjątku

```python
class OutOfStockError(Exception):
    """Za mało towaru w magazynie."""
```

To cała definicja:

- `class OutOfStockError` tworzy nowy typ o tej nazwie; zwyczajowo nazwa wyjątku kończy się na `Error`,
- `(Exception)` znaczy „ten typ jest **rodzajem** `Exception`” — dziedziczy po nim wszystko, czego
  potrzebuje wyjątek: komunikat, traceback, możliwość zgłoszenia i złapania,
- ciało klasy to sam docstring (zamiast niego może stać `pass`). Nic więcej nie trzeba.

Klasy dokładnie omawia moduł 04 — tutaj wystarczy ten jeden wzorzec. Taki wyjątek zgłaszasz i łapiesz
jak każdy inny:

```python
def reserve(stock, product, quantity):
    available = stock.get(product, 0)
    if quantity > available:
        raise OutOfStockError(
            f"{product}: dostępne {available}, zamówiono {quantity}"
        )
    stock[product] = available - quantity
    return stock[product]

stock = {"kawa": 3}
try:
    reserve(stock, "kawa", 5)
except OutOfStockError as error:
    print(f"Nie udało się: {error}")
    # Nie udało się: kawa: dostępne 3, zamówiono 5

reserve(stock, "kawa", 2)   # 1
```

Obiekt wyjątku zna swój komunikat i typ:

```python
error = OutOfStockError("kawa: dostępne 3, zamówiono 5")
str(error)             # 'kawa: dostępne 3, zamówiono 5'
type(error).__name__   # 'OutOfStockError'
error.args             # ('kawa: dostępne 3, zamówiono 5',)
```

## Rodzina wyjątków

Własne wyjątki zwykle mają wspólną bazę — wtedy jednym `except` złapiesz całą rodzinę:

```python
class ShopError(Exception):
    """Wspólna baza błędów sklepu."""

class OutOfStockError(ShopError):
    """Za mało towaru w magazynie."""

class PaymentError(ShopError):
    """Płatność została odrzucona."""
```

```
Exception
└── ShopError
    ├── OutOfStockError
    └── PaymentError
```

Który `except` złapie który wyjątek:

| zgłoszony wyjątek | `except OutOfStockError` | `except PaymentError` | `except ShopError` | `except Exception` |
|---|---|---|---|---|
| `OutOfStockError` | łapie | nie | łapie | łapie |
| `PaymentError` | nie | łapie | łapie | łapie |
| `ShopError` | nie | nie | łapie | łapie |

Relację między typami sprawdzisz przez `issubclass(PaymentError, ShopError)` → `True`, a typ konkretnego
obiektu — przez `isinstance(error, ShopError)`. Klasę bazową też można zgłosić: `raise ShopError("...")`
przydaje się dla błędów, które nie mają własnej podklasy.

Własny wyjątek może dziedziczyć także po wbudowanym. Wtedy kod, który łapie wbudowany typ, złapie i Twój:

```python
class NegativeQuantityError(ValueError):
    """Ilość nie może być ujemna."""

try:
    raise NegativeQuantityError("ilość: -2")
except ValueError as error:
    print(type(error).__name__, error)
    # NegativeQuantityError ilość: -2
```

## Tłumaczenie wyjątków: `raise ... from ...` — krok po kroku

Funkcja sklepu nie powinna zalewać wywołującego szczegółami technicznymi. Jeśli w środku słownik zgłosi
`KeyError`, lepiej zamienić go na błąd z dziedziny — ale bez gubienia przyczyny:

```python
PRICES = {"kawa": 18.5, "herbata": 12.0}

class UnknownProductError(ShopError):
    """Produktu nie ma w cenniku."""

def price_of(product):
    try:
        return PRICES[product]
    except KeyError as error:
        raise UnknownProductError(
            f"nie ma w cenniku: {product!r}"
        ) from error

try:
    price_of("sok")
except UnknownProductError as error:
    print(error)                   # nie ma w cenniku: 'sok'
    print(repr(error.__cause__))   # KeyError('sok')
```

| krok | co się dzieje |
|---|---|
| `PRICES["sok"]` | Python zgłasza `KeyError('sok')` |
| `except KeyError as error` | `error` to ten `KeyError` |
| `raise UnknownProductError(...) from error` | powstaje nowy wyjątek, a jego `__cause__` to zapamiętany `KeyError` |
| wywołujący | łapie `UnknownProductError` — nie musi wiedzieć, że w środku był słownik |

Traceback pokazuje oba wyjątki i mówi, że pierwszy był **bezpośrednią przyczyną** drugiego:

```
KeyError: 'sok'

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  ...
UnknownProductError: nie ma w cenniku: 'sok'
```

Bez `from` Python też pokaże oba wyjątki, ale z innym zdaniem: *During handling of the above exception,
another exception occurred* — „podczas obsługi tamtego wyjątku wystąpił kolejny”. Brzmi to jak błąd
w samym bloku `except`, a nie jak celowa zamiana. Jeśli przyczyna jest zupełnie nieistotna,
`raise ... from None` ją ukryje.

## Kiedy własny wyjątek, a kiedy wbudowany

- **Zły typ argumentu** to błąd programisty — zgłaszaj zwykły `TypeError`. Nikt nie powinien go
  „obsługiwać”; trzeba poprawić kod, który wywołuje funkcję.
- **Sytuacja z dziedziny**, na którą wywołujący może sensownie zareagować (brak towaru, za mało środków,
  nieznany produkt) — własny wyjątek z czytelnym komunikatem.

## Typowe błędy

**Klasa bez `(Exception)`** — zwykłej klasy nie da się zgłosić:

```python
# ❌ raise OutOfStockError() → TypeError:
#    exceptions must derive from BaseException
class OutOfStockError:
    """Za mało towaru."""

# ✅
class OutOfStockError(Exception):
    """Za mało towaru."""
```

**Ogólne `Exception` zamiast własnego typu** — wywołujący nie ma czego złapać osobno:

```python
# ❌ złapie go tylko except Exception — razem ze wszystkim innym
raise Exception("za mało towaru")
# ✅ except OutOfStockError łapie dokładnie ten przypadek
raise OutOfStockError("za mało towaru")
```

**Rozpoznawanie błędu po treści komunikatu** — komunikaty się zmieniają, typy nie:

```python
except ShopError as error:
    # ❌ wystarczy przeredagować komunikat i warunek przestanie działać
    if "towaru" in str(error):
        ...

# ✅ osobny except dla każdego typu
except OutOfStockError:
    ...
except PaymentError:
    ...
```

**Zamiana wyjątku bez `from`** — traceback sugeruje błąd w obsłudze, a nie celową zamianę:

```python
except KeyError:
    # ❌ „During handling of the above exception...”
    raise UnknownProductError("nie ma w cenniku")

except KeyError as error:
    # ✅ „...was the direct cause...” i __cause__
    raise UnknownProductError("nie ma w cenniku") from error
```

**Zmiana danych przed sprawdzeniem** — wyjątek zostawia dane w połowie operacji:

```python
# ❌ ujemny stan zostaje w magazynie mimo błędu
stock[product] -= quantity
if stock[product] < 0:
    raise OutOfStockError(product)

# ✅ najpierw wszystkie sprawdzenia, potem zmiana
if quantity > stock[product]:
    raise OutOfStockError(product)
stock[product] -= quantity
```

## Zadanie: bank

Popraw hierarchię wyjątków i napisz cztery funkcje. Konta to słownik `nazwa → saldo`,
np. `{"Ala": 100.0, "Ola": 50.0}`.

**Wyjątki.** W kodzie startowym wszystkie cztery klasy dziedziczą bezpośrednio po `Exception`.
Popraw je tak, żeby `BankError` dziedziczył po `Exception` (to wspólna baza), a `AccountNotFoundError`,
`InsufficientFundsError` i `InvalidAmountError` — po `BankError`.

1. **`parse_amount(text)`** — zamienia napis z kwotą na `float`, akceptując spacje na brzegach
   i przecinek dziesiętny: `parse_amount(" 12,50 ")` → `12.5`.
   - `text`, który nie jest napisem → `TypeError` (zwykły, nie błąd banku),
   - napis, który nie jest liczbą (np. `"abc"`, `""`, `"12 zł"`) → `InvalidAmountError` z komunikatem
     `niepoprawna kwota: 'abc'` (napis w oryginalnej postaci, wstawiony przez `!r`). Zgłoś go przez
     `raise ... from error` — przyczyną (`__cause__`) ma być oryginalny `ValueError` z `float()`,
   - kwota mniejsza lub równa zeru → `InvalidAmountError` z komunikatem zaczynającym się od
     `kwota musi być dodatnia`.
2. **`withdraw(accounts, name, amount)`** — wypłaca `amount` z konta `name`, zapisuje nowe saldo
   w `accounts` i je zwraca: `withdraw({"Ala": 100.0}, "Ala", 30)` → `70.0`. Wypłata całego salda
   jest dozwolona. Sprawdzaj w tej kolejności:
   1. `amount`, który nie jest liczbą (`int` albo `float`, ale nie `bool`) → `TypeError`,
   2. `amount <= 0` → `InvalidAmountError` z komunikatem `kwota musi być dodatnia: -5` (liczba
      w takiej postaci, w jakiej ją podano),
   3. brak konta → `AccountNotFoundError` z komunikatem `nie ma konta: 'Jan'`, zgłoszony przez
      `raise ... from` z `KeyError` jako przyczyną,
   4. saldo mniejsze niż kwota → `InsufficientFundsError` z komunikatem
      `brak środków: saldo 50.00, potrzeba 80.00` (obie liczby z dwoma miejscami po przecinku).

   Przy każdym błędzie `accounts` zostaje bez zmian.
3. **`transfer(accounts, source, target, amount)`** — przelewa `amount` z konta `source` na `target`
   i zwraca krotkę nowych sald `(saldo source, saldo target)`: dla kont `{"Ala": 100.0, "Ola": 50.0}`
   wywołanie `transfer(accounts, "Ala", "Ola", 30)` → `(70.0, 80.0)`.
   - `source == target` → sam `BankError` (nie żadna z podklas) z komunikatem
     `przelew na to samo konto: 'Ala'`,
   - brak konta docelowego → `AccountNotFoundError` z komunikatem `nie ma konta: 'Jan'`,
   - pozostałe błędy (kwota, konto źródłowe, saldo) — jak w `withdraw`; wykorzystaj tę funkcję.

   Przy każdym błędzie **żadne** saldo się nie zmienia — także wtedy, gdy brakuje konta docelowego.
4. **`try_withdraw(accounts, name, amount)`** — robi to samo co `withdraw`, ale zamiast zgłaszać błąd
   banku zwraca napis:
   - po udanej wypłacie: `"OK: saldo 70.00"` (nowe saldo z dwoma miejscami po przecinku),
   - po dowolnym błędzie banku: nazwa klasy błędu, dwukropek, spacja i komunikat, np.
     `"InsufficientFundsError: brak środków: saldo 50.00, potrzeba 80.00"` albo
     `"AccountNotFoundError: nie ma konta: 'Jan'"`.

   `TypeError` (np. dla kwoty `"10"`) nie jest błędem banku — ma polecieć dalej.
