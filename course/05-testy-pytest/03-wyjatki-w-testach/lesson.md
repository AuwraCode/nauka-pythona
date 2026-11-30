# Wyjątki w testach

Zgłaszanie błędów to też część zachowania funkcji. Jeśli funkcja ma odrzucić złe dane, a zamiast
tego po cichu zwraca bzdurny wynik, to jest to błąd — i test powinien go wyłapać. W tej lekcji
przykładem będzie wypłata z konta (plik `bank.py`):

```python
def withdraw(balance, amount):
    """Zwraca saldo po wypłacie kwoty amount."""
    if not isinstance(amount, (int, float)):
        raise TypeError(
            "kwota musi być liczbą, "
            f"a jest typu {type(amount).__name__}"
        )
    if amount <= 0:
        raise ValueError(f"kwota musi być dodatnia, a jest {amount}")
    if amount > balance:
        raise ValueError(
            f"brak środków: saldo {balance}, wypłata {amount}"
        )
    return balance - amount
```

## `pytest.raises` — test, który oczekuje wyjątku

Kod, który ma zgłosić wyjątek, umieść w bloku `with pytest.raises(TypWyjątku):`

```python
import pytest

from bank import withdraw


def test_withdraw_more_than_balance_fails():
    with pytest.raises(ValueError):
        withdraw(100, 150)
```

Co się dzieje w trzech możliwych sytuacjach:

| co robi kod w bloku `with` | wynik testu |
|---|---|
| zgłasza `ValueError` (albo jego podklasę) | ✅ test przechodzi — wyjątek zostaje „złapany” |
| kończy się bez wyjątku | ❌ `Failed: DID NOT RAISE ValueError` |
| zgłasza inny wyjątek, np. `TypeError` | ❌ ten wyjątek leci dalej i test oblewa |

Ostatni wiersz jest ważny: `pytest.raises(ValueError)` nie złapie `TypeError`. Dzięki temu
test sprawdza nie tylko to, **czy** funkcja zgłasza błąd, ale też **jaki**.

## `match` — sprawdź treść komunikatu

`withdraw` zgłasza `ValueError` z dwóch różnych powodów. Test „kwota ponad saldo” przeszedłby
też wtedy, gdyby funkcja przez pomyłkę narzekała na ujemną kwotę. Parametr `match` sprawdza,
czy komunikat wyjątku zawiera podany fragment:

```python
def test_withdraw_more_than_balance_reports_missing_money():
    with pytest.raises(ValueError, match="brak środków"):
        withdraw(100, 150)
```

Gdy komunikat jest inny (tu test z `match="dodatnia"` dostał błąd braku środków), pytest
pokazuje obie wersje:

```
E   AssertionError: Regex pattern did not match.
E     Expected regex: 'dodatnia'
E     Actual message: 'brak środków: saldo 100, wypłata 150'
```

`match` to **wyrażenie regularne** szukane w komunikacie funkcją `re.search`. Wystarczy więc
fragment („brak środków”), a nie cały komunikat. Uważaj tylko na znaki specjalne regexów:
`.`, `+`, `*`, `?`, `(`, `)`, `[`. Gdy chcesz dopasować tekst dosłownie, użyj `re.escape`:

```python
import re

re.escape("saldo 100, wypłata 150.5")
# 'saldo\\ 100,\\ wypłata\\ 150\\.5'

with pytest.raises(
    ValueError, match=re.escape("saldo 100, wypłata 150.5")
):
    withdraw(100, 150.5)
```

## `as excinfo` — dobierz się do wyjątku

Czasem chcesz sprawdzić więcej niż fragment komunikatu. Po `as` dostajesz obiekt z informacją
o złapanym wyjątku — **po wyjściu** z bloku `with`:

```python
def test_negative_amount_message():
    with pytest.raises(ValueError) as excinfo:
        withdraw(100, -5)
    assert excinfo.type is ValueError
    assert str(excinfo.value) == "kwota musi być dodatnia, a jest -5"
```

`excinfo.value` to sam wyjątek, a `str(excinfo.value)` — jego komunikat.

## Brak wyjątku też trzeba sprawdzić

Testy samych błędów nie wystarczą. Funkcja, która odrzuca **wszystko**, przeszłaby je bez
trudu. Dlatego sprawdź też dane leżące tuż przy granicy, które mają przejść — tu: wypłata
całego salda:

```python
def test_withdraw_whole_balance():
    assert withdraw(100, 100) == 0
```

Do takiego testu nie potrzeba niczego specjalnego: gdyby funkcja zgłosiła wyjątek, test i tak
by oblał.

## Złe dane w tabeli

`pytest.raises` dobrze łączy się z parametryzacją — jeden test, cała lista złych danych:

```python
@pytest.mark.parametrize("amount", ["50", None, [50]])
def test_withdraw_rejects_non_numbers(amount):
    with pytest.raises(TypeError, match="liczbą"):
        withdraw(100, amount)


@pytest.mark.parametrize("amount", [0, -5])
def test_withdraw_rejects_non_positive_amount(amount):
    with pytest.raises(ValueError, match="dodatnia"):
        withdraw(100, amount)
```

Jeśli w danej sytuacji dopuszczasz dwa typy wyjątków, podaj krotkę:
`pytest.raises((TypeError, ValueError))`. Rób to tylko wtedy, gdy specyfikacja naprawdę tak mówi.

## Typowe błędy

**`try` / `except` zamiast `pytest.raises`** — gdy funkcja nie zgłosi wyjątku, test i tak
przejdzie, bo nic go nie obleje:

```python
def test_withdraw_more_than_balance_fails():
    # ❌ przechodzi także wtedy, gdy wyjątku nie ma
    try:
        withdraw(100, 150)
    except ValueError:
        pass


def test_withdraw_more_than_balance_fails():
    # ✅ brak wyjątku = oblany test
    with pytest.raises(ValueError):
        withdraw(100, 150)
```

**Asercje wewnątrz bloku `with`, pod linią, która zgłasza wyjątek** — wyjątek przerywa blok,
więc te linie nigdy się nie wykonają:

```python
with pytest.raises(ValueError) as excinfo:
    withdraw(100, -5)
    # ❌ martwy kod — nie wykona się nigdy
    assert "dodatnia" in str(excinfo.value)

with pytest.raises(ValueError) as excinfo:
    withdraw(100, -5)
# ✅ po wyjściu z bloku
assert "dodatnia" in str(excinfo.value)
```

**Zbyt ogólny wyjątek** — `pytest.raises(Exception)` złapie wszystko, także `TypeError` z literówki
w samym teście albo `AttributeError` z błędu w funkcji:

```python
# ❌ przejdzie przy każdym błędzie
with pytest.raises(Exception):
    withdraw(100, 150)

# ✅ dokładnie ten błąd
with pytest.raises(ValueError, match="brak środków"):
    withdraw(100, 150)
```

**Znaki specjalne w `match`** — `+`, `(`, `.` i inne mają w regexach specjalne znaczenie.
`match="+48"` kończy się błędem `Invalid regex pattern provided to 'match': nothing to repeat`:

```python
# ❌ niepoprawny regex
pytest.raises(ValueError, match="+48 600")
# ✅ tekst dosłownie
pytest.raises(ValueError, match=re.escape("+48 600"))
```

**Same testy błędów** — bez testów poprawnych wyników funkcja, która odrzuca wszystko albo
liczy źle, przejdzie niezauważona. Sprawdzaj obie strony: co ma przejść i co ma zostać odrzucone.

## Zadanie

Napisz testy funkcji **`parse_time(text)`**. Zaimportuj ją na początku pliku:
`from target import parse_time`.

`parse_time` zamienia godzinę zapisaną jako `GG:MM` na liczbę minut, które upłynęły od północy:
`"7:05"` → `425`, `"12:30"` → `750`. Godzina może mieć jedną albo dwie cyfry, minuty — zawsze
dokładnie dwie. Spacje na początku i na końcu napisu są ignorowane: `" 8:30 "` → `510`.

Błędy, które zgłasza:

| sytuacja | wyjątek | komunikat zawiera |
|---|---|---|
| `text` nie jest napisem (np. `None`, liczba) | `TypeError` | `napisem` |
| napis nie ma postaci `GG:MM` (np. `"12-30"`, `"12:3"`) | `ValueError` | `format` |
| godzina spoza zakresu 0–23 | `ValueError` | `godzina` |
| minuty spoza zakresu 0–59 | `ValueError` | `minuty` |

Napisz **co najmniej 6 testów**: sprawdź poprawne wyniki (także na granicach zakresów)
i każdy wiersz tabeli z błędami. Do błędów użyj `pytest.raises` z `match=` — dopiero komunikat
mówi, który z czterech błędów wystąpił. Lekcja jest zaliczona, gdy testy przechodzą
na poprawnej implementacji i wyłapują każdą z zepsutych.
