# Moduły i pakiety

Gdy program rośnie, jeden plik przestaje wystarczać. Kod dzieli się wtedy na **moduły** (pliki `.py`)
i **pakiety** (foldery z modułami), a `import` pozwala korzystać w jednym pliku z tego, co zdefiniowano
w innym. Z importów korzystasz od początku kursu (`import json`, `from pathlib import Path`) — teraz
zobaczysz, co się przy nich naprawdę dzieje.

## Moduł to plik `.py`

Przykłady w tej lekcji działają w takim projekcie:

```
sklep/
├── main.py
├── prices.py
└── pricing/
    ├── __init__.py
    ├── vat.py
    └── discounts.py
```

Plik `prices.py` jest modułem o nazwie `prices`:

```python
"""Ceny brutto."""
VAT = 0.23


def gross(net):
    return round(net * (1 + VAT), 2)


# tylko na potrzeby przykładu
print(f"wykonuję moduł prices, __name__ = {__name__!r}")
```

W `main.py` (ten sam folder) importujesz go na kilka sposobów:

```python
import prices
# prices.gross(100) -> 123.0, prices.VAT -> 0.23
from prices import gross, VAT     # gross(100) — bez przedrostka
import prices as p                # p.gross(100) — krótszy alias
from prices import gross as brutto
```

## Import wykonuje moduł — tylko raz

`import prices` szuka pliku `prices.py`, **wykonuje cały jego kod od góry do dołu** i zapamiętuje
powstały obiekt modułu w słowniku `sys.modules`. Kolejny import tego samego modułu nie wykonuje już
pliku, tylko bierze gotowy obiekt z `sys.modules`:

```python
import sys

import prices   # wypisze: wykonuję moduł prices, __name__ = 'prices'
import prices   # nic nie wypisze — moduł jest już w pamięci
"prices" in sys.modules   # True
```

Dlatego kod na najwyższym poziomie modułu powinien tylko **definiować** rzeczy (funkcje, klasy, stałe),
a nie robić coś, co ma skutki uboczne — `print`, `input()`, zapis plików czy wywołania testowe wykonałyby
się przy każdym imporcie, także wtedy, gdy ktoś chce tylko użyć jednej funkcji.

## Gdzie Python szuka modułów

Lista folderów do przeszukania leży w `sys.path`. Na początku jest folder uruchomionego skryptu, dalej
biblioteka standardowa i zainstalowane pakiety. Python bierze **pierwszy** pasujący plik — dlatego własny
plik `json.py` albo `random.py` w folderze projektu przesłania moduł standardowy:

```python
# app.py, a obok niego Twój plik json.py
import json
json.dumps({"a": 1})
# AttributeError: module 'json' has no attribute 'dumps'
# (consider renaming '.../json.py' since it has the same name
# as the standard library module named 'json' ...)
```

Testy w tym kursie same dopisują folder do `sys.path` (fixture `monkeypatch.syspath_prepend`), żeby
zaimportować pakiety utworzone w katalogu tymczasowym.

## `__name__` i `if __name__ == "__main__"`

Każdy moduł ma zmienną `__name__` z własną nazwą. Wyjątek: plik uruchomiony bezpośrednio
(`python prices.py`) dostaje nazwę `"__main__"`.

| jak uruchamiasz | `__name__` w pliku `prices.py` |
|---|---|
| `python prices.py` | `'__main__'` |
| `import prices` w `main.py` | `'prices'` |
| `import pricing.vat` (dla pliku `pricing/vat.py`) | `'pricing.vat'` |
| `python -m pricing.vat` | `'__main__'` |

Ten warunek pozwala w jednym pliku mieć funkcje do importowania **i** kod uruchamiany tylko wtedy,
gdy plik jest programem głównym:

```python
def gross(net):
    return round(net * (1 + VAT), 2)


if __name__ == "__main__":
    # wykona się przy `python prices.py`, ale nie przy `import prices`
    print(gross(100))
```

Twój kod z edytora testy importują jako moduł `solution` — w nim `__name__` to `"solution"`, więc
blok `if __name__ == "__main__":` nie wykona się podczas testów.

## Pakiet to folder z `__init__.py`

```python
import pricing.vat                      # pricing.vat.gross(100)
from pricing import vat                 # vat.gross(100)
from pricing.vat import gross           # gross(100)
```

Plik `__init__.py` wykonuje się przy pierwszym imporcie pakietu (albo czegokolwiek z jego środka).
Może być pusty, a może wystawiać na zewnątrz najważniejsze rzeczy, żeby użytkownik nie musiał pamiętać,
w którym module leżą:

```python
# pricing/__init__.py
"""Pakiet z cenami."""
from .vat import gross   # teraz działa też: from pricing import gross
```

Kropka to **import względny** — „z tego samego pakietu”. Moduły pakietu importują się nim nawzajem:

```python
# pricing/discounts.py
from .vat import gross


def black_friday(net):
    return round(gross(net) * 0.7, 2)   # black_friday(100) -> 86.1
```

Import względny działa tylko w module, który jest częścią pakietu. Plik uruchomiony ścieżką
(`python pricing/discounts.py`) nie wie, że należy do pakietu, i kończy się błędem
`ImportError: attempted relative import with no known parent package`. Moduł z pakietu uruchamiasz przez
`python -m pricing.discounts` (z folderu `sklep`) — wtedy pakiet jest znany, a `__name__` to `"__main__"`.

## Moduł to też obiekt

Zaimportowany moduł to zwykły obiekt z atrybutami. Kilka z nich ustawia Python:

```python
import pricing
import pricing.vat

pricing.vat.__name__
# 'pricing.vat'
pricing.vat.__file__
# '.../sklep/pricing/vat.py' — pełna ścieżka do pliku
pricing.__file__
# '.../sklep/pricing/__init__.py' — dla pakietu to jego __init__.py
pricing.__doc__
# 'Pakiet z cenami.' — docstring z początku pliku
pricing.__path__
# ['.../sklep/pricing'] — atrybut, który mają tylko pakiety
hasattr(pricing.vat, "__path__")   # False — vat to zwykły moduł
```

Atrybuty da się czytać, gdy ich nazwa jest napisem w zmiennej:

```python
getattr(pricing.vat, "VAT")        # 0.23 — to samo co pricing.vat.VAT
hasattr(pricing.vat, "net")        # False — takiego atrybutu nie ma
getattr(pricing.vat, "net", None)
# None — wartość domyślna zamiast AttributeError
callable(pricing.vat.gross)        # True — to funkcja, można ją wywołać
callable(pricing.vat.VAT)          # False — liczby nie da się wywołać
[name for name in dir(pricing.vat) if not name.startswith("_")]
# ['VAT', 'gross']
```

Folder pakietu wyznaczysz z `__file__`: `Path(pricing.__file__).parent` to `Path('.../sklep/pricing')` —
dalej działa wszystko, co znasz z lekcji o `pathlib`.

## Import po nazwie: `importlib.import_module`

Instrukcja `import` wymaga nazwy wpisanej w kodzie. Gdy nazwa modułu przychodzi jako napis — z pliku
konfiguracyjnego, z listy wtyczek, od użytkownika — użyj `importlib.import_module`:

```python
import importlib

# to samo co import pricing.discounts
module = importlib.import_module("pricing.discounts")
module.black_friday(200)           # 172.2
module is pricing.discounts        # True — ten sam obiekt z sys.modules
```

| wywołanie | wynik |
|---|---|
| `import_module("pricing.discounts")` | moduł (po kropkach, jak w `import`) |
| `import_module("pricing.nie_ma")` | `ModuleNotFoundError` |
| `import_module("pricing.vat.py")` | `ModuleNotFoundError` — `.py` to nie część nazwy modułu |
| `import_module("")` | `ValueError: Empty module name` |

Tak działają systemy wtyczek: aplikacja nie zna wtyczek z góry, tylko przegląda folder pakietu, importuje
każdy moduł po nazwie i sprawdza, czy ma umówioną funkcję (np. `run`). Moduł bez niej po prostu pomija.

## Typowe błędy

**Plik nazwany jak moduł standardowy** — `json.py`, `random.py` czy `csv.py` w projekcie przesłania bibliotekę:

```python
# ❌ plik json.py w folderze projektu
import json
json.dumps({})
# AttributeError: module 'json' has no attribute 'dumps'
# ✅ nazwij plik po swojemu, np. json_tools.py —
# wtedy import json bierze moduł standardowy
```

**Kod „luzem” w module** — wykonuje się przy każdym imporcie:

```python
def gross(net):
    return round(net * 1.23, 2)

print(gross(100))            # ❌ wypisze się u każdego, kto zrobi import

if __name__ == "__main__":   # ✅ tylko przy uruchomieniu pliku
    print(gross(100))
```

**Ścieżka zamiast nazwy modułu** — `import_module` przyjmuje nazwę z kropkami, nie ścieżkę pliku:

```python
importlib.import_module("pricing/vat.py")   # ❌ ModuleNotFoundError
importlib.import_module("pricing.vat")      # ✅
```

**Uruchamianie modułu z pakietu ścieżką** — import względny nie ma wtedy pakietu:

```python
# ❌ python pricing/discounts.py  -> ImportError:
#    attempted relative import with no known parent package
# ✅ python -m pricing.discounts
#    (z folderu, w którym leży pakiet pricing)
```

## Zadanie: wtyczki

Napisz mechanizm wtyczek do przetwarzania tekstu. Wtyczka to moduł z funkcją `run(text)`. Testy tworzą
w katalogu tymczasowym pakiety i dopisują ten katalog do `sys.path`:

```
textplugins/
├── __init__.py
├── upper.py          run(text) -> text.upper()
├── reverse.py        run(text) -> text[::-1]
├── word_count.py     run(text) -> len(text.split())
├── _helpers.py       ma run, ale nazwa zaczyna się od _
│                     -> to nie wtyczka
├── broken.py         brak funkcji run
├── not_callable.py   run = "to nie jest funkcja"
├── notes.txt         to nie jest moduł Pythona
└── extra/            podpakiet
    ├── __init__.py
    └── shout.py      run(text) -> text + "!"
emptyplugins/
└── __init__.py       pakiet bez wtyczek
```

1. **`load_plugin(module_name)`** — importuje moduł o podanej nazwie przez `importlib.import_module`
   i zwraca **obiekt modułu**: `load_plugin("textplugins.upper").run("Ala")` → `"ALA"`.
   - Moduł bez atrybutu `run` (np. `"textplugins.broken"` albo `"math"`) → `AttributeError`.
   - `run`, którego nie da się wywołać (`"textplugins.not_callable"`) → `TypeError`.
   - `module_name`, które nie jest napisem (`None`, `42`, lista) → `TypeError`.
   - Nieistniejący moduł (także `"textplugins.upper.py"`) → `ModuleNotFoundError`, a pusta nazwa →
     `ValueError` — oba zgłosi samo `import_module`.
   - Dwa wywołania z tą samą nazwą zwracają **ten sam** obiekt — ten, który leży w `sys.modules`
     (wystarczy, że korzystasz z `import_module`).
2. **`find_plugins(package_name)`** — importuje pakiet i zwraca posortowaną listę **pełnych** nazw modułów
   z plików `.py` leżących bezpośrednio w jego folderze — bez `__init__.py` i bez nazw zaczynających się
   od `_`. Podfoldery i pliki innego typu pomiń. Sprawdzenia, czy moduł ma `run`, tu nie ma.
   - `find_plugins("textplugins")` → `["textplugins.broken", "textplugins.not_callable", "textplugins.reverse", "textplugins.upper", "textplugins.word_count"]`
   - `find_plugins("textplugins.extra")` → `["textplugins.extra.shout"]`, `find_plugins("emptyplugins")` → `[]`
   - Zwykły moduł zamiast pakietu (bez atrybutu `__path__`, np. `"textplugins.upper"` albo `"math"`) → `ValueError`.
   - `package_name`, które nie jest napisem → `TypeError`; nieistniejący pakiet → `ModuleNotFoundError`.
3. **`run_plugins(package_name, text)`** — dla każdej nazwy z `find_plugins` ładuje wtyczkę przez `load_plugin`
   i wywołuje jej `run(text)`. Zwraca słownik: **krótka nazwa** modułu (ostatni człon po kropce) → wynik.
   Moduły, które `load_plugin` odrzuca (`AttributeError` albo `TypeError`), pomiń.
   - `run_plugins("textplugins", "Ala ma kota")` → `{"reverse": "atok am alA", "upper": "ALA MA KOTA", "word_count": 3}`
   - `run_plugins("textplugins.extra", "hej")` → `{"shout": "hej!"}`, `run_plugins("emptyplugins", "hej")` → `{}`
   - `text`, który nie jest napisem → `TypeError`; nieistniejący pakiet → `ModuleNotFoundError`.
