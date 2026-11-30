# Parametryzacja testów

Nawet prosta funkcja ma wiele przypadków do sprawdzenia. Weźmy ocenę z kolokwium (plik `school.py`):

```python
def grade(points):
    """Ocena z kolokwium za 0–100 punktów."""
    if points >= 90:
        return 5
    if points >= 75:
        return 4
    if points >= 50:
        return 3
    return 2
```

Testy z poprzedniej lekcji wyglądałyby tak:

```python
def test_grade_for_95_points():
    assert grade(95) == 5


def test_grade_for_80_points():
    assert grade(80) == 4


def test_grade_for_60_points():
    assert grade(60) == 3
```

Trzy funkcje różnią się tylko liczbami. Każdy kolejny przypadek to kopiuj-wklej — a przy
kopiowaniu łatwo zmienić nazwę, a zapomnieć o wartości.

## `@pytest.mark.parametrize` — jeden test, wiele przypadków

Dekorator `parametrize` dostaje **nazwy parametrów** i **listę przypadków**. Funkcja testu
przyjmuje parametry o tych samych nazwach:

```python
import pytest

from school import grade


@pytest.mark.parametrize(
    ("points", "expected"),
    [
        (95, 5),
        (80, 4),
        (60, 3),
        (20, 2),
    ],
)
def test_grade(points, expected):
    assert grade(points) == expected
```

Krok po kroku, co robi z tym pytest:

1. Czyta z dekoratora nazwy parametrów: `points` i `expected`.
2. Z każdej krotki na liście tworzy **osobny test** i nadaje mu nazwę z wartości w nawiasach
   kwadratowych.
3. Uruchamia funkcję testu z wartościami z krotki wstawionymi w miejsce parametrów.
4. Każdy przypadek ma własny wynik — oblany jeden nie zatrzymuje pozostałych.

| test | `points` | `expected` | wywołanie |
|---|---|---|---|
| `test_grade[95-5]` | `95` | `5` | `test_grade(points=95, expected=5)` |
| `test_grade[80-4]` | `80` | `4` | `test_grade(points=80, expected=4)` |
| `test_grade[60-3]` | `60` | `3` | `test_grade(points=60, expected=3)` |
| `test_grade[20-2]` | `20` | `2` | `test_grade(points=20, expected=2)` |

```
$ uv run pytest -v
test_school.py::test_grade[95-5] PASSED                          [ 25%]
test_school.py::test_grade[80-4] PASSED                          [ 50%]
test_school.py::test_grade[60-3] PASSED                          [ 75%]
test_school.py::test_grade[20-2] PASSED                          [100%]
```

Nowy przypadek to teraz jedna linijka w tabeli. Nazwy parametrów możesz też podać jednym
napisem: `"points, expected"` działa tak samo jak `("points", "expected")`.

## Jeden parametr

Gdy parametr jest jeden, lista zawiera po prostu wartości — bez krotek:

```python
@pytest.mark.parametrize("points", [0, 25, 49])
def test_less_than_50_points_fails(points):
    assert grade(points) == 2
```

pytest utworzy trzy testy: `test_less_than_50_points_fails[0]`, `[25]` i `[49]`.

## Czytelne nazwy przypadków: `pytest.param`

Nazwa z wartości (`[89-4]`) nie mówi, **po co** jest dany przypadek. Opakuj go w `pytest.param`
i podaj `id`:

```python
@pytest.mark.parametrize(
    ("points", "expected"),
    [
        pytest.param(89, 4, id="tuz pod progiem"),
        pytest.param(90, 5, id="dokladnie prog"),
    ],
)
def test_grade_5_threshold(points, expected):
    assert grade(points) == expected
```

Testy nazywają się wtedy `test_grade_5_threshold[tuz pod progiem]` i
`test_grade_5_threshold[dokladnie prog]`. W `id` unikaj polskich znaków: w terminalu pytest
zamienia je na kody (`żółw` → `\u017c\xf3\u0142w`). Ta aplikacja pokazuje je normalnie.

## Kilka dekoratorów — każdy z każdym

Dekoratory `parametrize` można układać jeden nad drugim. pytest uruchomi wtedy test dla
**każdej kombinacji** wartości:

```python
@pytest.mark.parametrize("points", [90, 100])
@pytest.mark.parametrize("bonus", [0, 5])
def test_bonus_keeps_top_grade(points, bonus):
    assert grade(points + bonus) == 5
```

2 × 2 = 4 testy: `[0-90]`, `[0-100]`, `[5-90]` i `[5-100]` (najpierw `bonus`, potem `points`).
Uważaj na rozmiar: trzy dekoratory po 10 wartości to już 1000 testów.

## Jak dobierać przypadki: klasy i granice

Liczba przypadków nie zastąpi ich różnorodności. Dwadzieścia wierszy z wynikiem 80–85 punktów
sprawdza dwadzieścia razy to samo. Zamiast tego:

1. Podziel możliwe dane na **klasy**, w których funkcja zachowuje się tak samo,
   i weź z każdej klasy jednego przedstawiciela.
2. Dopisz przypadki **po obu stronach każdej granicy** między klasami.

| klasa | przedstawiciel | granica — po obu stronach |
|---|---|---|
| 0–49 pkt → 2 | `20` | `49` → 2, `50` → 3 |
| 50–74 pkt → 3 | `60` | `74` → 3, `75` → 4 |
| 75–89 pkt → 4 | `80` | `89` → 4, `90` → 5 |
| 90–100 pkt → 5 | `95` | `100` → 5 (koniec skali) |

Z parametryzacją cała ta tabelka to kilkanaście krótkich linijek. Komentarz przy wierszu mówi,
co dany przypadek sprawdza — dzięki temu widać też, czego jeszcze brakuje.

## Typowe błędy

**Nazwy w dekoratorze inne niż parametry funkcji** — pytest nie uruchomi żadnego przypadku
i zgłosi błąd już przy zbieraniu testów:

```python
# ❌ point zamiast points
@pytest.mark.parametrize(("point", "expected"), [(95, 5)])
def test_grade(points, expected): ...
# In test_school.py::test_grade: function uses no argument 'point'

# ✅ te same nazwy
@pytest.mark.parametrize(("points", "expected"), [(95, 5)])
def test_grade(points, expected): ...
```

**Wartości niezgrupowane w krotki** — przy kilku parametrach każdy przypadek to jedna krotka:

```python
# ❌ cztery luźne liczby
@pytest.mark.parametrize(("points", "expected"), [95, 5, 80, 4])
# in "parametrize" expected a sequence of values, ... got int: 95

# ✅ dwa przypadki
@pytest.mark.parametrize(("points", "expected"), [(95, 5), (80, 4)])
```

**Pętla zamiast parametryzacji** — pierwszy oblany przypadek przerywa pętlę, więc reszty
nie sprawdzisz, a w wynikach widać jeden test zamiast kilku:

```python
# ❌ jeden test, wynik „wszystko albo nic”
def test_grades():
    for points, expected in [(95, 5), (75, 4), (20, 2)]:
        assert grade(points) == expected


# ✅ trzy testy, każdy z osobnym wynikiem
@pytest.mark.parametrize(
    ("points", "expected"), [(95, 5), (75, 4), (20, 2)]
)
def test_grade(points, expected):
    assert grade(points) == expected
```

**Same typowe przypadki, żadnej granicy** — błąd `>` zamiast `>=` przejdzie przez taką tabelkę
niezauważony:

```python
# ❌ trzy razy ta sama klasa
[(95, 5), (92, 5), (97, 5), (80, 4)]
# ✅ obie strony granic
[(95, 5), (90, 5), (89, 4), (75, 4), (74, 3), (50, 3), (49, 2)]
```

## Zadanie

Napisz sparametryzowane testy funkcji **`slugify(text, separator="-")`**. Zaimportuj ją
na początku pliku: `from target import slugify`.

`slugify` zamienia tytuł artykułu na fragment adresu URL (tzw. *slug*), np.
`"Zażółć gęślą jaźń"` → `"zazolc-gesla-jazn"`. Reguły:

1. Wielkie litery zamienia na małe.
2. Polskie litery zamienia na odpowiedniki bez ogonków i kresek (`ą` → `a`, `ł` → `l`, `Ż` → `z` itd.).
3. Cyfry zostawia bez zmian.
4. Każdy ciąg innych znaków (spacji, przecinków, wykrzykników…) zamienia na **jeden** separator.
5. Na początku i na końcu wyniku nigdy nie ma separatora.
6. Separator można zmienić drugim argumentem: `slugify("Ala ma kota", "_")` → `"ala_ma_kota"`.

Gdy w tekście nie ma ani liter, ani cyfr, wynikiem jest pusty napis: `slugify("?!")` → `""`.
Dla argumentu, który nie jest napisem, `slugify` zgłasza `TypeError` — tego jeszcze nie testuj
(to temat następnej lekcji).

Napisz **co najmniej 8 przypadków testowych**, w tym co najmniej jeden test sparametryzowany
przez `@pytest.mark.parametrize` (każdy wiersz tabeli to osobny przypadek). Lekcja jest
zaliczona, gdy testy przechodzą na poprawnej implementacji i wyłapują każdą z zepsutych.
