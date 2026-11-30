# Mockowanie

Prawdziwy kod rzadko żyje sam. Pyta zegar o godzinę, wysyła e-maile, pobiera dane z internetu,
losuje. W testach to kłopot: wynik zależy od pory dnia, testy wysyłają prawdziwe wiadomości,
a bez sieci w ogóle nie działają. Rozwiązanie to **podmiana zależności na czas testu**: zamiast
prawdziwego zegara — zegar, który zawsze pokazuje tę samą godzinę, zamiast serwera poczty —
obiekt, który tylko zapamiętuje, co miał wysłać.

Przykład w tej lekcji to moduł sklepu (plik `shop.py`):

```python
import datetime


def now():
    """Aktualny czas — osobna funkcja, żeby testy mogły ją podmienić."""
    return datetime.datetime.now()


def greeting():
    return "Dzień dobry" if now().hour < 18 else "Dobry wieczór"


def send_email(address, subject):
    """Wysyła e-mail przez serwer poczty
    (w prawdziwym programie: przez sieć).
    """
    raise ConnectionError("brak połączenia z serwerem poczty")


def confirm_order(order):
    send_email(order["email"], f"Zamówienie {order['id']} przyjęte")
    return "potwierdzono"
```

Test `greeting()` bez podmiany przechodzi rano, a oblewa wieczorem. Test `confirm_order()`
bez podmiany wysłałby prawdziwy e-mail — tutaj kończy się `ConnectionError`.

## `monkeypatch.setattr` — podmiana na czas testu

Wbudowany fixture `monkeypatch` podmienia atrybut obiektu (np. funkcję w module) i **sam
przywraca oryginał po teście**:

```python
import datetime

import shop


def test_greeting_in_the_morning(monkeypatch):
    monkeypatch.setattr(
        shop, "now", lambda: datetime.datetime(2026, 3, 9, 8, 0)
    )
    assert shop.greeting() == "Dzień dobry"


def test_greeting_in_the_evening(monkeypatch):
    monkeypatch.setattr(
        shop, "now", lambda: datetime.datetime(2026, 3, 9, 18, 0)
    )
    assert shop.greeting() == "Dobry wieczór"
```

Krok po kroku, co się dzieje w pierwszym teście:

| moment | `shop.now` to… |
|---|---|
| przed testem | prawdziwa funkcja `now` |
| po `monkeypatch.setattr(...)` | `lambda`, która zawsze zwraca 9 marca, 8:00 |
| `shop.greeting()` | `greeting` szuka nazwy `now` w swoim module **w chwili wywołania** — znajduje lambdę, więc godzina to 8 |
| po teście | znowu prawdziwa funkcja — monkeypatch ją przywrócił |

Dlatego podmiana działa: funkcja odczytuje nazwy z modułu dopiero wtedy, gdy jest wywoływana.
Godzina 18:00 w drugim teście to od razu przypadek graniczny.

Inne przydatne metody `monkeypatch`:

| wywołanie | co robi na czas testu |
|---|---|
| `monkeypatch.setattr(obiekt, "nazwa", wartość)` | podmienia atrybut (funkcję, stałą) |
| `monkeypatch.setenv("API_URL", "http://test")` | ustawia zmienną środowiskową |
| `monkeypatch.delenv("API_KEY", raising=False)` | usuwa zmienną środowiskową |
| `monkeypatch.setitem(config, "debug", True)` | podmienia wartość w słowniku |

## Podmieniaj tam, gdzie się szuka

Podmiana działa tylko w module, w którym kod **szuka** nazwy. Weźmy dwa pliki:

```python
# clock.py
import datetime


def now():
    return datetime.datetime.now()


# report.py
from clock import now


def report_header():
    return f"Raport z dnia {now():%d.%m.%Y}"
```

`from clock import now` kopiuje do `report` nazwę `now`. Podmiana w `clock` nic nie zmieni
w `report`:

```python
FIXED = datetime.datetime(2026, 3, 9, 12, 0)

# ❌ report dalej używa prawdziwego zegara
monkeypatch.setattr(clock, "now", lambda: FIXED)
# ✅ report_header() == "Raport z dnia 09.03.2026"
monkeypatch.setattr(report, "now", lambda: FIXED)
```

Typów wbudowanych w ogóle nie da się zmienić: `monkeypatch.setattr(datetime.datetime, "now", ...)`
kończy się błędem `TypeError: cannot set 'now' attribute of immutable type 'datetime.datetime'`.
Dlatego kod, który zależy od zegara, ukrywa go we własnej funkcji (`now()`, `today()`) —
taką funkcję testy podmienią bez trudu.

## `Mock` — obiekt, który udaje i zapamiętuje

Lambda wystarcza, gdy podmiana ma tylko coś zwrócić. Gdy chcesz sprawdzić, **jak** kod jej użył
(ile razy, z jakimi argumentami), sięgnij po `Mock` z modułu `unittest.mock`:

```python
from unittest.mock import Mock

fake = Mock(return_value=42)
fake(1, 2, key="x")
# 42 — Mock przyjmie każde argumenty i zwróci return_value
fake.called              # True
fake.call_count          # 1
fake.call_args           # call(1, 2, key='x')

fake.assert_called_once_with(1, 2, key="x")
# zgadza się — nic się nie dzieje
fake.assert_called_once_with(1, 3)
# AssertionError: expected call not found.
# Expected: mock(1, 3)
#   Actual: mock(1, 2, key='x')
```

Najważniejsze sprawdzenia:

| metoda / atrybut | sprawdza |
|---|---|
| `assert_called_once_with(...)` | było dokładnie jedno wywołanie i miało te argumenty |
| `assert_called_with(...)` | ostatnie wywołanie miało te argumenty |
| `assert_not_called()` | nie było żadnego wywołania |
| `call_count` | liczba wywołań |
| `call_args_list` | lista wszystkich wywołań, np. `[call('a'), call('b')]` |

### `side_effect` — błąd albo kolejne wyniki

`side_effect` mówi, co ma się stać przy wywołaniu. Wyjątek zostanie zgłoszony, a lista daje
kolejne wyniki — po jednym na wywołanie:

```python
flaky = Mock(side_effect=[ConnectionError("timeout"), "ok"])
flaky()     # ConnectionError: timeout
flaky()     # 'ok'
flaky()     # StopIteration — lista się skończyła
```

Tak sprawdzisz, co robi kod, gdy serwer raz nie odpowie, a za drugim razem już tak.

## Mock w miejsce prawdziwej funkcji

`monkeypatch` i `Mock` najczęściej występują razem: monkeypatch wstawia mocka, test wywołuje
kod, a na końcu sprawdza wynik i wywołania mocka:

```python
from unittest.mock import Mock

import shop


def test_confirm_order_sends_email(monkeypatch):
    send_email = Mock()
    monkeypatch.setattr(shop, "send_email", send_email)

    result = shop.confirm_order({"id": 7, "email": "ala@example.com"})

    assert result == "potwierdzono"
    send_email.assert_called_once_with(
        "ala@example.com", "Zamówienie 7 przyjęte"
    )
```

To samo da się zrobić `unittest.mock.patch` — podmiana trwa do końca bloku `with`:

```python
from unittest.mock import patch


def test_confirm_order_with_patch():
    with patch("shop.send_email") as send_email:
        shop.confirm_order({"id": 7, "email": "ala@example.com"})
    send_email.assert_called_once()
```

W testach pytest oba sposoby są w porządku. `monkeypatch` jest prostszy, `patch` spotkasz
w wielu istniejących projektach.

Podmiany bywają dwojakie. **Stub** (zaślepka) tylko zwraca ustaloną wartość — jak zegar, który
zawsze pokazuje 8:00. **Mock** zapamiętuje wywołania, żeby test mógł je sprawdzić — jak udawany
serwer poczty. W praktyce na oba mówi się „mock”.

## Typowe błędy

**Podmiana w złym miejscu** — kod szuka nazwy w swoim module, a typów wbudowanych nie da się zmienić:

```python
# ❌ TypeError: immutable type
monkeypatch.setattr(datetime.datetime, "now", fake_now)
# ✅ tam, gdzie greeting() szuka now
monkeypatch.setattr(shop, "now", fake_now)
```

**Podmiana zwykłym przypisaniem** — oryginał nie wraca po teście, więc mock „przecieka” do
następnych testów:

```python
# ❌ zostaje na zawsze
shop.send_email = Mock()
# ✅ przywrócone po teście
monkeypatch.setattr(shop, "send_email", Mock())
```

**`return_value` zamiast `side_effect` dla wyjątku** — mock **zwraca** obiekt wyjątku, zamiast
go zgłosić, więc kod obsługi błędów nigdy się nie uruchomi:

```python
# ❌ wywołanie zwraca ConnectionError('timeout')
Mock(return_value=ConnectionError("timeout"))
# ✅ wywołanie zgłasza wyjątek
Mock(side_effect=ConnectionError("timeout"))
```

**Sprawdzenie samego faktu wywołania** — `called` przejdzie, nawet gdy kod pomylił argumenty:

```python
# ❌ nie wiadomo z czym
assert send_email.called
# ✅
send_email.assert_called_once_with(
    "ala@example.com", "Zamówienie 7 przyjęte"
)
```

**Mock bez specyfikacji przyjmie każde wywołanie** — także z błędną liczbą argumentów.
`create_autospec` tworzy mocka z sygnaturą prawdziwej funkcji:

```python
from unittest.mock import create_autospec

fake = Mock()
fake("ala@example.com")
# ❌ przechodzi, choć brakuje argumentu subject

fake = create_autospec(shop.send_email)
fake("ala@example.com")
# ✅ TypeError: missing a required argument: 'subject'
```

## Zadanie

Napisz testy przypomnień o płatnościach. Moduł `target` zawiera trzy funkcje — zaimportuj cały
moduł, bo będziesz podmieniać jego funkcje: `import target`, a w testach wywołuj
`target.remind_unpaid(...)`.

- **`target.today()`** — zwraca dzisiejszą datę (`datetime.date`). Podmień ją w testach, żeby
  „dziś” było zawsze tym samym dniem.
- **`target.send_sms(phone, text)`** — wysyła SMS przez bramkę operatora. W testach nie ma sieci,
  więc prawdziwa funkcja zawsze zgłasza `ConnectionError`. Podmień ją na `Mock`.
- **`target.remind_unpaid(invoices)`** — to ją testujesz. `invoices` to lista słowników
  z kluczami `"number"` (numer faktury), `"phone"` (telefon klienta), `"due"` (termin płatności,
  `datetime.date`) i `"paid"` (`True`, jeśli faktura jest opłacona).

  Dla każdej **nieopłaconej** faktury, której termin płatności przypada **jutro** (dzień po
  `today()`), funkcja wywołuje **jeden raz**
  `send_sms(phone, f"Jutro mija termin płatności faktury {number}.")`.
  Gdy `send_sms` zgłosi `ConnectionError`, funkcja pomija tę fakturę i zajmuje się następnymi.
  Zwraca listę numerów faktur, dla których SMS został wysłany, w kolejności z listy `invoices`.

Napisz **co najmniej 5 testów**. Każdy podmienia `target.today` i `target.send_sms` przez
`monkeypatch` — najwygodniej we własnym fixturze. Sprawdzaj zarówno zwracaną listę, jak i to,
z jakimi argumentami i ile razy wywołano `send_sms`. Lekcja jest zaliczona, gdy testy przechodzą
na poprawnej implementacji i wyłapują każdą z zepsutych.
