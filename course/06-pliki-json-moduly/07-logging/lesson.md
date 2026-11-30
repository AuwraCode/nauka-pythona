# Logowanie zamiast print

`print` świetnie sprawdza się przy pierwszych programach, ale w prawdziwej aplikacji szybko zaczyna
przeszkadzać: nie da się go wyłączyć bez zmiany kodu, wszystkie komunikaty są tak samo ważne, mieszają
się z normalnym wynikiem programu, nie mają godziny ani informacji, skąd pochodzą. Do komunikatów
o tym, **co program robi**, służy moduł `logging` z biblioteki standardowej.

## Logger modułu

Każdy moduł tworzy na górze pliku własny logger — i tylko tyle:

```python
import logging

logger = logging.getLogger(__name__)
```

`__name__` (z poprzedniej lekcji) to nazwa modułu, np. `"sklep.zamowienia"`, więc każdy wpis wie, z którego
miejsca programu pochodzi. Nazwy z kropkami tworzą drzewo: logger `"sklep.zamowienia"` jest dzieckiem
loggera `"sklep"`, a wpisy wędrują w górę drzewa aż do głównego loggera (*root*), gdzie zwykle czeka
konfiguracja. `logging.getLogger` z tą samą nazwą zawsze zwraca ten sam obiekt.

## Poziomy

Każdy wpis ma poziom ważności, a każda metoda loggera odpowiada jednemu z nich:

| poziom | wartość | metoda | kiedy |
|---|---|---|---|
| `DEBUG` | 10 | `logger.debug()` | szczegóły przydatne przy szukaniu błędu: wartości pośrednie, każdy krok pętli |
| `INFO` | 20 | `logger.info()` | normalny przebieg: start, koniec, podsumowanie |
| `WARNING` | 30 | `logger.warning()` | coś nie tak, ale program działa dalej: pominięty wiersz, brak opcjonalnego pliku |
| `ERROR` | 40 | `logger.error()` | operacja się nie udała |
| `CRITICAL` | 50 | `logger.critical()` | program nie może działać dalej |

Logger przepuszcza tylko wpisy o poziomie **co najmniej** takim jak jego próg. Bez żadnej konfiguracji
próg wynosi `WARNING`, a wpisy trafiają na standardowe wyjście błędów (stderr) — sam komunikat, bez ozdób:

```python
logger = logging.getLogger("sklep")
logger.warning("Mało towaru: %s", "masło")  # stderr: Mało towaru: masło
logger.info("Start")
# nic — INFO (20) jest poniżej progu WARNING (30)
logger.debug("Szczegóły")                   # nic
```

Dlatego „zgubione” wpisy `info` i `debug` to najczęściej nie błąd w kodzie, tylko brak konfiguracji.

## Treść wpisu: `%s` zamiast f-stringa

Wartości do komunikatu przekazujesz jako kolejne argumenty, a w tekście zostawiasz znaczniki:

```python
logger.info("Wczytano %d wierszy z pliku %s", 42, "dane.csv")
# Wczytano 42 wierszy z pliku dane.csv
logger.info("Cena: %.2f zł, produkt: %r", 4.5, "Masło")
# Cena: 4.50 zł, produkt: 'Masło'
```

| znacznik | wstawia | przykład |
|---|---|---|
| `%s` | `str(wartość)` | `dane.csv` |
| `%r` | `repr(wartość)` — napis w apostrofach | `'Masło'` |
| `%d` | liczbę całkowitą | `42` |
| `%.2f` | liczbę z dwoma miejscami po przecinku | `4.50` |

Logger składa tekst dopiero wtedy, gdy wpis naprawdę zostanie zapisany — wpis `debug` przy wyłączonym
poziomie DEBUG nic nie kosztuje. Narzędzia do przeglądania logów potrafią też grupować wpisy po szablonie
(`"Wczytano %d wierszy z pliku %s"`), czego przy f-stringu nie da się zrobić.

## Konfiguracja: tylko w programie głównym

Moduły z funkcjami tylko **tworzą** logger i piszą do niego. O tym, które wpisy i gdzie trafiają, decyduje
aplikacja — raz, przy starcie, najczęściej przez `logging.basicConfig`:

```python
# main.py
import logging

from sklep import orders

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO, format="%(levelname)s %(name)s: %(message)s"
    )
    orders.run()
```

Z takim formatem `logger.info("Start")` w module `sklep` daje linię `INFO sklep: Start`, a wpisy `debug`
są odrzucane. Ten sam kod uruchomiony z `level=logging.DEBUG` pokaże też szczegóły — bez zmiany modułów.

`basicConfig` działa tylko raz: jeśli główny logger ma już jakiś handler (bo ktoś wcześniej wywołał
`basicConfig` albo kod działa pod pytestem), kolejne wywołanie po cichu nic nie robi.

## Wyjątki w logach: `logger.exception`

W bloku `except` użyj `logger.exception(...)` — to wpis na poziomie `ERROR`, do którego logging sam
dołącza traceback obsługiwanego wyjątku:

```python
try:
    open("cennik.txt", encoding="utf-8")
except FileNotFoundError:
    logger.exception("Nie udało się wczytać cennika")
```

Z formatem z poprzedniej sekcji na ekranie pojawi się (traceback w skrócie):

```
ERROR sklep: Nie udało się wczytać cennika
Traceback (most recent call last):
  File "sklep.py", line 13, in <module>
    open("cennik.txt", encoding="utf-8")
FileNotFoundError: [Errno 2] No such file or directory: 'cennik.txt'
```

`logger.error("...: %s", error)` zapisałby tylko jedną linię, bez informacji, gdzie wyjątek powstał.
Informację o wyjątku wpis przechowuje w atrybucie `exc_info` — przy `exception()` to krotka
`(typ, wyjątek, traceback)`, przy zwykłym `error()` — `None`.

## Handlery i dwa progi

Pod spodem `basicConfig` tworzy **handler** — obiekt, który zapisuje wpisy w konkretne miejsce
(`StreamHandler` — na ekran, `FileHandler` — do pliku), z własnym formatem i własnym progiem:

```python
import logging
from pathlib import Path

logger = logging.getLogger("sklep")
logger.setLevel(logging.DEBUG)

console = logging.StreamHandler()
# na ekran tylko ostrzeżenia i błędy
console.setLevel(logging.WARNING)
file_handler = logging.FileHandler(Path("sklep.log"), encoding="utf-8")
# do pliku wszystko
file_handler.setLevel(logging.DEBUG)
logger.addHandler(console)
logger.addHandler(file_handler)
```

Wpis musi przejść dwa sita: najpierw próg loggera, potem próg każdego handlera z osobna:

| wpis | próg loggera `DEBUG` | ekran (`WARNING`) | plik (`DEBUG`) |
|---|---|---|---|
| `logger.debug("Liczę rabat dla koszyka 7")` | przechodzi | — | zapisany |
| `logger.info("Zamówienie przyjęte")` | przechodzi | — | zapisany |
| `logger.warning("Mało towaru: masło")` | przechodzi | wypisany | zapisany |

Gdyby próg loggera wynosił `WARNING`, wpisy `debug` i `info` odpadłyby już na pierwszym sicie i nie trafiłyby
nawet do pliku, choć handler pliku przyjmuje wszystko.

## Testowanie logów: `caplog`

Pytest ma fixture `caplog`, który przechwytuje wpisy w trakcie testu. `caplog.set_level` ustawia próg
wybranego loggera, a `caplog.records` to lista wpisów — każdy ma m.in. `levelname`, `name` (nazwę loggera),
`getMessage()` (gotowy tekst) i `exc_info`:

```python
def test_low_stock_is_a_warning(caplog):
    caplog.set_level(logging.DEBUG, logger="sklep")
    check_stock({"masło": 1})
    result = [
        (record.levelname, record.getMessage())
        for record in caplog.records
    ]
    assert result == [("WARNING", "Mało towaru: masło")]
```

Testy z zadania wyglądają właśnie tak — a fixture `capsys` sprawdza dodatkowo, że nic nie trafiło na ekran przez `print`.

## Typowe błędy

**`print` w kodzie z funkcjami** — komunikatu nie da się wyłączyć ani przekierować, miesza się z wynikiem programu:

```python
print(f"Pominięto wiersz {number}")                 # ❌
logger.warning("Pominięto wiersz %d", number)       # ✅
```

**Funkcje modułu `logging` zamiast loggera modułu** — wpisy idą przez główny logger i tracą nazwę modułu:

```python
# ❌ wpis z loggera "root" — nie wiadomo, skąd przyszedł
logging.info("Zapisano raport")
# ✅ wpis z loggera "sklep.raporty"
logger = logging.getLogger(__name__)
logger.info("Zapisano raport")
```

**`basicConfig` w module z funkcjami** — moduł narzuca konfigurację całej aplikacji, a drugie wywołanie i tak niczego nie zmieni:

```python
# sklep/raporty.py
# ❌ decyzja, która należy do programu głównego
logging.basicConfig(level=logging.DEBUG)
# ✅ w module tylko logger; basicConfig w main.py
logger = logging.getLogger(__name__)
```

**`logger.error(error)` w `except`** — zostaje sam komunikat, bez tracebacku:

```python
except ValueError as error:
    # ❌ jedna linia, nie wiadomo, gdzie wyjątek powstał
    logger.error(error)
    # ✅ poziom ERROR + traceback
    logger.exception("Nie udało się zapisać raportu")
```

**f-string w komunikacie** — tekst jest składany, nawet gdy poziom jest wyłączony:

```python
# ❌ str(cart) liczy się zawsze, nawet gdy DEBUG jest wyłączony
logger.debug(f"Koszyk: {cart}")
# ✅ tylko wtedy, gdy wpis będzie zapisany
logger.debug("Koszyk: %s", cart)
```

## Zadanie: import zamówień z logami

Sklep dostaje zamówienia w pliku tekstowym (`encoding="utf-8"`), po jednym w linii: `klient;kwota`.
Napisz import, który **niczego nie wypisuje** (`print` jest zabroniony), tylko loguje przez logger modułu.

Na górze pliku utwórz **`logger = logging.getLogger(__name__)`** (w testach jego nazwa to `"solution"`)
i używaj go we wszystkich funkcjach. Nie wywołuj `basicConfig` ani nie dodawaj handlerów.

1. **`parse_order(line)`** — zamienia linię na krotkę `(klient, kwota)`: klient bez spacji na brzegach, kwota
   jako `float`, także z przecinkiem dziesiętnym. `parse_order(" Jan ; 15,99 ")` → `("Jan", 15.99)`,
   `parse_order("Ewa;0")` → `("Ewa", 0.0)`. Ta funkcja nic nie loguje.
   - Liczba średników różna od jednego (`"Anna Nowak"`, `"Anna;12;13"`) → `ValueError`.
   - Pusty klient (`";12"`) → `ValueError`; kwota, która nie jest liczbą (`"Anna;abc"`, `"Anna;"`) → `ValueError`;
     kwota ujemna → `ValueError`.
   - `line`, która nie jest napisem → `TypeError`.
2. **`load_orders(path)`** — wczytuje plik i zwraca listę krotek z poprawnych linii, w kolejności z pliku.
   Linie numeruj od 1 (puste też dostają numer), a każdą przed parsowaniem obetnij z białych znaków (`strip()`).
   Wpisy w logu — dokładnie te, w tej kolejności:
   - na początku, zanim otworzysz plik: `INFO` — `Wczytuję zamówienia z pliku zamowienia.txt` (sama nazwa pliku, `path.name`),
   - pusta linia: bez wpisu,
   - poprawna linia: `DEBUG` — `Linia 5: Piotr Zieliński, 99.90 zł` (kwota z dwoma miejscami po przecinku),
   - linia, dla której `parse_order` zgłasza `ValueError`: `WARNING` — `Pominięto linię 2: 'Jan Kowalski;abc'`
     (obcięta linia przez `%r`, czyli w apostrofach),
   - na końcu: `INFO` — `Wczytano zamówień: 3, pominięto linii: 3`.

   `path` inne niż `Path` → `TypeError` (zanim cokolwiek zalogujesz); brak pliku → `FileNotFoundError` leci dalej
   (w logu zostaje tylko pierwszy wpis `INFO`).
3. **`total_amount(path)`** — suma kwot z `load_orders`, zaokrąglona do 2 miejsc. Gdy pliku nie ma, złap
   **tylko** `FileNotFoundError`, zaloguj go przez `logger.exception` z komunikatem
   `Nie można policzyć sumy, brak pliku brak.txt` (nazwa pliku z `path.name`) i zwróć `0.0`.
   Inne błędy — np. `TypeError` dla `None` — mają polecieć dalej.

Testy używają takiego pliku `zamowienia.txt`:

```
Anna Nowak;120.50
Jan Kowalski;abc

Ola;-5
  Piotr Zieliński ; 99,90  
bez średnika
Ewa;0
```

`load_orders` zwraca dla niego `[("Anna Nowak", 120.5), ("Piotr Zieliński", 99.9), ("Ewa", 0.0)]`,
a `total_amount` → `220.4`. Na poziomie `DEBUG` testy oczekują takiej listy par `(poziom, komunikat)`:

```python
[
    ("INFO", "Wczytuję zamówienia z pliku zamowienia.txt"),
    ("DEBUG", "Linia 1: Anna Nowak, 120.50 zł"),
    ("WARNING", "Pominięto linię 2: 'Jan Kowalski;abc'"),
    ("WARNING", "Pominięto linię 4: 'Ola;-5'"),
    ("DEBUG", "Linia 5: Piotr Zieliński, 99.90 zł"),
    ("WARNING", "Pominięto linię 6: 'bez średnika'"),
    ("DEBUG", "Linia 7: Ewa, 0.00 zł"),
    ("INFO", "Wczytano zamówień: 3, pominięto linii: 3"),
]
```

Na poziomie `INFO` znikają z niej wpisy `DEBUG`. Wszystkie wpisy muszą pochodzić z loggera `"solution"`.
