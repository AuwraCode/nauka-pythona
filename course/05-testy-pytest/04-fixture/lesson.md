# Fixture'y

Wiele testów zaczyna się tak samo: utwórz obiekt, dodaj do niego dane, przygotuj plik. Gdy
ten sam początek powtarza się w dziesięciu testach, każda zmiana oznacza dziesięć poprawek.
**Fixture** to przygotowanie wydzielone do osobnej funkcji, które pytest sam przekazuje testom.

Przykład w tej lekcji to koszyk w sklepie (plik `cart.py`):

```python
class Cart:
    """Koszyk w sklepie internetowym; ceny w złotych."""

    def __init__(self):
        self.items = []

    def add(self, name, price, quantity=1):
        if quantity < 1:
            raise ValueError("ilość musi być dodatnia")
        self.items.append((name, price, quantity))

    def total(self):
        return sum(
            price * quantity for _, price, quantity in self.items
        )
```

## `@pytest.fixture` — przygotowanie w jednym miejscu

Fixture to funkcja z dekoratorem `@pytest.fixture`. Test prosi o nią, podając parametr
**o tej samej nazwie**:

```python
import pytest

from cart import Cart


@pytest.fixture
def cart():
    return Cart()


def test_new_cart_is_empty(cart):
    assert cart.total() == 0
```

Nie wywołujesz `cart()` samodzielnie — robi to pytest.

## Fixture korzystający z innego fixture'a

Fixture też może prosić o inne fixture'y. Tak powstaje łańcuch przygotowań:

```python
@pytest.fixture
def full_cart(cart):
    cart.add("chleb", 5)
    cart.add("mleko", 3, quantity=2)
    return cart


def test_total_counts_quantity(full_cart):
    assert full_cart.total() == 11
```

Krok po kroku, co robi pytest przed uruchomieniem `test_total_counts_quantity`:

| krok | co się dzieje |
|---|---|
| 1 | test ma parametr `full_cart` → pytest szuka fixture'a o tej nazwie |
| 2 | `full_cart` potrzebuje `cart` → najpierw powstaje `cart()`, czyli pusty koszyk |
| 3 | `full_cart(cart)` dodaje chleb i dwa mleka, zwraca koszyk |
| 4 | test dostaje ten koszyk jako `full_cart` i sprawdza sumę: 5 + 2 · 3 = 11 |
| 5 | po teście obiekty idą do kosza — **następny test dostaje nowe** |

Ostatni krok jest kluczowy: każdy test zaczyna od świeżych danych, więc testy nie wpływają
na siebie nawzajem, nawet jeśli zmieniają otrzymany obiekt.

## `yield` — przygotowanie i sprzątanie

Gdy po teście trzeba posprzątać (zamknąć połączenie, usunąć plik), użyj `yield` zamiast
`return`. Kod przed `yield` wykona się przed testem, a kod po nim — po teście, nawet gdy test
obleje:

```python
@pytest.fixture
def resource():
    print("\nprzygotowanie")
    yield "zasób"
    print("sprzątanie")


def test_uses_resource(resource):
    print(f"test dostał: {resource}")
```

Uruchomione przez `uv run pytest -q -s` (`-s` pokazuje wynik `print`) wypisze kolejno:

```
przygotowanie
test dostał: zasób
.sprzątanie
```

Kropka to zaliczony test — sprzątanie następuje dopiero po nim.

## Wbudowane fixture'y i `tmp_path`

pytest ma gotowe fixture'y, o które prosisz tak samo — samą nazwą parametru. Najczęściej
przydają się:

| fixture | co daje |
|---|---|
| `tmp_path` | nowy, pusty katalog tymczasowy dla każdego testu (obiekt `Path`) |
| `tmp_path_factory` | fabryka katalogów tymczasowych — dla fixture'ów o szerszym zasięgu |
| `capsys` | przechwycony `print`: `capsys.readouterr().out` |
| `monkeypatch` | podmiana funkcji i zmiennych na czas testu — temat następnej lekcji |

### Pliki w pigułce

Pliki dokładnie omawia moduł 06. Do testów wystarczy kilka metod obiektu `Path` z modułu `pathlib`:

```python
def test_note_is_saved(tmp_path):
    # ścieżka: katalog / nazwa pliku
    note = tmp_path / "note.txt"
    # zapis całego pliku (nadpisuje)
    note.write_text("Kupić mleko\n", encoding="utf-8")
    # czy plik istnieje
    assert note.exists()
    # odczyt całego pliku
    assert note.read_text(encoding="utf-8") == "Kupić mleko\n"
    assert [path.name for path in tmp_path.iterdir()] == ["note.txt"]


def test_other_test_gets_new_directory(tmp_path):
    # pusto — to inny katalog niż wyżej
    assert list(tmp_path.iterdir()) == []
```

`tmp_path` to za każdym razem inny katalog, więc testy nie nadpisują sobie plików i nie zostawiają
śmieci w projekcie. Zawsze podawaj `encoding="utf-8"` — bez tego polskie znaki na Windowsie
mogą się zepsuć.

## Zasięg fixture'a (`scope`)

Domyślnie fixture powstaje od nowa dla każdego testu (`scope="function"`). Można to zmienić:

| `scope` | fixture powstaje |
|---|---|
| `"function"` (domyślnie) | dla każdego testu osobno |
| `"class"` | raz dla klasy z testami |
| `"module"` | raz dla całego pliku z testami |
| `"session"` | raz na całe uruchomienie pytesta |

Szerszy zasięg opłaca się, gdy przygotowanie jest drogie (np. duży plik z danymi, który testy
tylko czytają). Przy obiektach, które testy **zmieniają**, jest groźny — zmiany przechodzą
do następnych testów:

```python
@pytest.fixture(scope="module")
def shared_cart():
    return Cart()


def test_add_bread(shared_cart):
    shared_cart.add("chleb", 5)
    assert shared_cart.total() == 5
    # przechodzi


def test_add_milk(shared_cart):
    shared_cart.add("mleko", 3)
    assert shared_cart.total() == 3
    # ❌ assert 8 == 3 — chleb został z poprzedniego testu
```

Taki test przechodzi albo oblewa w zależności od tego, co uruchomiło się przed nim — to najgorszy
rodzaj błędów w testach. Zasada: zostań przy domyślnym zasięgu, dopóki testy nie są naprawdę wolne.

Fixture o szerokim zasięgu nie może korzystać z węższego — `tmp_path` w fixturze
`scope="module"` kończy się błędem `ScopeMismatch`. Wtedy użyj `tmp_path_factory.mktemp("dane")`.

Fixture'y używane w wielu plikach z testami umieszcza się w pliku `conftest.py` — pytest
udostępnia je wszystkim testom w tym katalogu bez importowania.

## Typowe błędy

**Wywołanie fixture'a jak zwykłej funkcji** — pytest od razu przerywa test:
`Fixture "cart" called directly. Fixtures are not meant to be called directly`.

```python
def test_new_cart_is_empty():
    assert cart().total() == 0      # ❌ wywołanie fixture'a


def test_new_cart_is_empty(cart):   # ✅ fixture jako parametr
    assert cart.total() == 0
```

**Fixture bez `return`** — test dostaje `None` i wywraca się na
`AttributeError: 'NoneType' object has no attribute 'total'`:

```python
@pytest.fixture
def cart():
    Cart()           # ❌ obiekt powstaje i od razu ginie

@pytest.fixture
def cart():
    return Cart()    # ✅
```

**Szeroki zasięg dla obiektu, który testy zmieniają** — wynik testu zależy od kolejności:

```python
# ❌ jeden koszyk dla wszystkich testów w pliku
@pytest.fixture(scope="module")
def cart():
    return Cart()

# ✅ nowy koszyk dla każdego testu
@pytest.fixture
def cart():
    return Cart()
```

**Pliki w katalogu projektu zamiast w `tmp_path`** — testy zostawiają śmieci, a dwa testy
z tą samą nazwą pliku psują sobie nawzajem dane:

```python
def test_note_is_saved():
    note = Path("note.txt")         # ❌ plik w bieżącym katalogu

def test_note_is_saved(tmp_path):
    note = tmp_path / "note.txt"    # ✅ osobny katalog dla każdego testu
```

**`tmp_path` w fixturze o szerokim zasięgu** — kończy się błędem `ScopeMismatch`:

```python
@pytest.fixture(scope="module")
def data_dir(tmp_path):           # ❌ ScopeMismatch
    return tmp_path

@pytest.fixture(scope="module")
def data_dir(tmp_path_factory):   # ✅ katalog wspólny dla modułu
    return tmp_path_factory.mktemp("dane")
```

## Zadanie

Napisz testy klasy **`TodoList`** — listy zadań zapisywanej w pliku tekstowym. Zaimportuj ją
na początku pliku: `from target import TodoList`.

- **`TodoList(path)`** — `path` to ścieżka do pliku (`Path`). Jeśli plik istnieje, lista wczytuje
  z niego zadania. Jeśli nie istnieje, lista startuje pusta — plik powstaje dopiero przy `save()`.
- **`add(title)`** — dodaje niezrobione zadanie na koniec listy. Spacje na brzegach tytułu są
  usuwane. Pusty tytuł (także z samych spacji) → `ValueError`. Tytuł, który już jest na liście
  → `ValueError`.
- **`complete(title)`** — oznacza zadanie jako zrobione. Tytuł, którego nie ma na liście → `ValueError`.
- **`pending()`** — zwraca listę tytułów **niezrobionych** zadań w kolejności dodania.
- **`save()`** — zapisuje do pliku `path` wszystkie zadania (także zrobione), w kolejności dodania
  i w kodowaniu UTF-8, nadpisując poprzednią zawartość. Każde zadanie to jedna linia zakończona
  znakiem `\n`: `[x] tytuł` dla zrobionego, `[ ] tytuł` dla niezrobionego. Na przykład:

  ```
  [x] Kupić mleko
  [ ] Wynieść śmieci
  ```

  Przy wczytywaniu puste linie w pliku są pomijane.

Napisz **co najmniej 7 testów**. Zdefiniuj co najmniej jeden **własny fixture** (np. ścieżkę
do pliku albo listę z kilkoma zadaniami) i twórz pliki wyłącznie w **`tmp_path`**. Sprawdź
nie tylko to, co lista pamięta, ale też to, co naprawdę trafia do pliku i co da się z niego
wczytać. Lekcja jest zaliczona, gdy testy przechodzą na poprawnej implementacji i wyłapują
każdą z zepsutych.
