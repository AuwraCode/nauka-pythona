# Pliki tekstowe

Plik tekstowy to ciąg znaków zapisany na dysku: notatki, konfiguracja, logi, dane do importu.
Python czyta go i zapisuje funkcją `open()`, a w tej lekcji zobaczysz, jak robić to bezpiecznie —
tak, żeby polskie litery przetrwały, a plik zawsze został poprawnie zamknięty.

## `open()` i `with`

```python
from pathlib import Path

path = Path("zakupy.txt")
with open(path, "w", encoding="utf-8") as file:
    file.write("mleko\n")
    file.write("chleb\n")
# tutaj plik jest już zamknięty, a dane — zapisane na dysku
```

`open()` zwraca obiekt pliku, a `with` pilnuje, żeby go zamknąć, gdy blok się skończy — nawet jeśli
w środku poleci wyjątek. Zamknięcie ma znaczenie: zapisywane dane czekają najpierw w buforze w pamięci
i trafiają na dysk najpóźniej przy zamknięciu. Plik zamknięty to też plik zwolniony — na Windowsie
otwartego pliku nie da się na przykład usunąć.

Po wyjściu z `with` obiekt `file` dalej istnieje, ale jest zamknięty: `file.closed` → `True`, a próba
odczytu kończy się `ValueError: I/O operation on closed file.`

## Tryby otwarcia

Drugi argument `open()` mówi, co chcesz z plikiem zrobić:

| tryb | znaczenie | gdy pliku nie ma | gdy plik jest |
|---|---|---|---|
| `"r"` (domyślny) | odczyt | `FileNotFoundError` | czyta od początku |
| `"w"` | zapis | tworzy pusty | **czyści go od razu przy otwarciu** |
| `"a"` | dopisywanie na końcu | tworzy pusty | dopisuje za dotychczasową treścią |
| `"x"` | utworzenie nowego pliku | tworzy pusty | `FileExistsError` |

Najgroźniejszy jest `"w"`: kasuje zawartość w chwili otwarcia, zanim cokolwiek zapiszesz. Jeśli zapis
ma zależeć od poprawności danych, sprawdź dane **przed** `open(path, "w", ...)`.

## Zapis: `write()` i `print(..., file=...)`

`write()` zapisuje dokładnie ten napis, który dostanie — **nie dodaje** końca linii. Zwraca liczbę
zapisanych znaków (`file.write("mleko\n")` → `6`). Znak `"\n"` trzeba dopisać samodzielnie.

`print()` z argumentem `file` działa jak zwykle — oddziela argumenty spacją (albo `sep`) i dodaje `"\n"`:

```python
with open(Path("raport.txt"), "w", encoding="utf-8") as file:
    print("Raport", "2026", sep=" — ", file=file)
    print("koniec", file=file)
# raport.txt: 'Raport — 2026\nkoniec\n'
```

Uwaga na `writelines()`: mimo nazwy też nie dodaje końców linii — `file.writelines(["a", "b"])` zapisze `'ab'`.

## Odczyt: cały plik albo linia po linii

Weź plik z czterema liniami — z pustą linią w środku, spacjami na brzegach i ostatnią linią bez `"\n"`:

```python
path.write_text("mleko\n\n  masło \nchleb", encoding="utf-8")

with open(path, encoding="utf-8") as file:
    content = file.read()
    # 'mleko\n\n  masło \nchleb' — cały plik jako jeden napis
```

Zwykle wygodniej przejść po pliku pętlą `for` — dostajesz wtedy linię po linii, **razem z `"\n"`** na końcu:

```python
with open(path, encoding="utf-8") as file:
    for line in file:
        print(repr(line), repr(line.rstrip("\n")), repr(line.strip()))
```

| obrót | `line` | `line.rstrip("\n")` | `line.strip()` |
|---|---|---|---|
| 1 | `'mleko\n'` | `'mleko'` | `'mleko'` |
| 2 | `'\n'` | `''` | `''` |
| 3 | `'  masło \n'` | `'  masło '` | `'masło'` |
| 4 | `'chleb'` | `'chleb'` | `'chleb'` |

`rstrip("\n")` usuwa tylko koniec linii, a `strip()` — wszystkie białe znaki z obu brzegów (spacje, tabulatory,
`"\n"`). Pusta linia po `strip()` to `''`, więc pominiesz ją warunkiem `if text:`. Ostatnia linia nie ma
`"\n"` — to normalne i kod musi to znieść.

Numery linii daje `enumerate()` — z `start=1`, bo edytory numerują linie od jedynki:

```python
with open(path, encoding="utf-8") as file:
    for number, line in enumerate(file, start=1):
        print(number, line.strip())
        # 1 mleko, 2 (pusta), 3 masło, 4 chleb
```

Gdy masz już cały tekst w napisie, podziel go przez `splitlines()`, a nie `split("\n")` — to drugie
zostawia pusty element po ostatnim `"\n"`: `"a\nb\n".split("\n")` → `['a', 'b', '']`, a
`"a\nb\n".splitlines()` → `['a', 'b']`.

## Kodowanie: zawsze `encoding="utf-8"`

Na dysku nie ma liter, są **bajty**. Kodowanie mówi, jak zamienić znaki na bajty i z powrotem.
W UTF-8 litery ASCII zajmują jeden bajt, a polskie znaki — dwa:

```python
"żółw".encode("utf-8")
# b'\xc5\xbc\xc3\xb3\xc5\x82w' — 4 znaki, ale 7 bajtów
```

Bez argumentu `encoding` Python użyje kodowania domyślnego dla systemu — na polskim Windowsie bywa
to `cp1250`. Plik zapisany w UTF-8 i odczytany jako `cp1250` daje krzaki:

```python
"żółw".encode("utf-8").decode("cp1250")   # 'ĹĽĂłĹ‚w'
```

W drugą stronę jest jeszcze gorzej: bajty z `cp1250` czytane jako UTF-8 kończą się wyjątkiem
`UnicodeDecodeError`. Dlatego **każde** `open()` w trybie tekstowym dostaje `encoding="utf-8"` —
przy zapisie i przy odczycie.

## Końce linii na różnych systemach

Windows kończy linie dwoma znakami `"\r\n"`, a macOS i Linux jednym `"\n"`. W trybie tekstowym Python
ukrywa tę różnicę: przy odczycie każdy koniec linii zamienia na `"\n"`, a przy zapisie `"\n"` zamienia na
koniec linii właściwy dla systemu. Plik z bajtami `b"a\r\nb\r\n"` przeczytasz więc jako `'a\n'` i `'b\n'`.
W kodzie używaj zawsze samego `"\n"`.

## Skróty z `pathlib`

Do małych plików, które czytasz albo zapisujesz w całości, wystarczą metody obiektu `Path`:

```python
# otwiera, czyta całość, zamyka
text = path.read_text(encoding="utf-8")
# otwiera w trybie "w", zapisuje, zamyka
path.write_text("mleko\nchleb\n", encoding="utf-8")
```

Do przetwarzania linia po linii i do dopisywania (`"a"`) używaj `open()` z `with`.

## Dopisywanie a ostatnia linia

Tryb `"a"` dopisuje za ostatnim znakiem pliku. Jeśli plik nie kończy się `"\n"`, nowy tekst skleja się
z ostatnią linią:

```python
with open(Path("dziennik.txt"), "w", encoding="utf-8") as file:
    file.write("poniedziałek\n")
    file.write("wtorek")              # brak "\n" na końcu

with open(Path("dziennik.txt"), "a", encoding="utf-8") as file:
    file.write("środa\n")
# dziennik.txt: 'poniedziałek\nwtorekśroda\n' —
# wtorek i środa w jednej linii
```

Pliki edytowane ręcznie często nie mają `"\n"` na końcu. Sprawdzisz to, czytając treść i wywołując
`text.endswith("\n")`.

## Typowe błędy

**Brak `encoding="utf-8"`** — na innym komputerze polskie litery zamieniają się w krzaki albo w `UnicodeDecodeError`:

```python
# ❌ kodowanie zależy od systemu
with open(path) as file:
    text = file.read()
# ✅ tak samo wszędzie
with open(path, encoding="utf-8") as file:
    text = file.read()
```

**Tryb `"w"` zamiast `"a"` przy dopisywaniu** — `"w"` najpierw czyści plik:

```python
# ❌ zostaje tylko ostatni wpis
with open(log, "w", encoding="utf-8") as file:
    file.write("nowy wpis\n")
# ✅ wpis trafia na koniec
with open(log, "a", encoding="utf-8") as file:
    file.write("nowy wpis\n")
```

**Zapomniany `"\n"` w `write()`** — wszystkie wpisy lądują w jednej linii:

```python
for city in ["Gdańsk", "Kraków"]:
    file.write(city)          # ❌ 'GdańskKraków'
    file.write(city + "\n")   # ✅ 'Gdańsk\nKraków\n'
```

**Porównywanie linii razem z `"\n"`** — linia z pętli `for` kończy się znakiem nowej linii:

```python
for line in file:
    # ❌ line to 'STOP\n', warunek nigdy nie jest spełniony
    if line == "STOP":
        break
    # ✅
    if line.rstrip("\n") == "STOP":
        break
```

**Praca na pliku po wyjściu z `with`** — po bloku plik jest już zamknięty:

```python
with open(path, encoding="utf-8") as file:
    pass
# ❌ ValueError: I/O operation on closed file.
lines = file.readlines()
# ✅ wszystko, co dotyczy pliku, wewnątrz with
with open(path, encoding="utf-8") as file:
    lines = file.readlines()
```

## Zadanie: notatki w pliku

Napisz funkcje prostego notatnika, w którym każda notatka zajmuje w pliku jedną linię. Każda funkcja
przyjmuje ścieżkę jako obiekt `Path` — dla czegokolwiek innego (np. napisu `"notatki.txt"` albo `None`)
zgłasza `TypeError`. Każdy plik otwieraj z `encoding="utf-8"`.

Dwie funkcje pomocnicze — testy sprawdzają je pośrednio, przez pozostałe funkcje:

- **`check_path(path)`** — `TypeError`, gdy `path` nie jest obiektem `Path`.
- **`check_note(note)`** — `TypeError`, gdy `note` nie jest napisem; `ValueError`, gdy zawiera znak `"\n"`
  albo jest pusta (napis z samych spacji też się liczy jako pusty).

Właściwe zadanie:

1. **`save_notes(path, notes)`** — zapisuje listę notatek do pliku, każdą w osobnej linii zakończonej `"\n"`,
   **nadpisując** dotychczasową zawartość. Zwraca liczbę zapisanych notatek.
   - `save_notes(path, ["kupić mleko", "zadzwonić do mamy"])` → `2`, a plik zawiera `"kupić mleko\nzadzwonić do mamy\n"`.
   - `save_notes(path, [])` → `0` i pusty plik.
   - `notes`, które nie jest listą (np. napis, krotka, `None`), albo lista z elementem innym niż napis → `TypeError`;
     pusta notatka albo notatka z `"\n"` → `ValueError`.
   - Gdy którakolwiek notatka jest zła, plik **zostaje bez zmian** — sprawdź wszystkie notatki, zanim
     otworzysz plik w trybie `"w"`.
2. **`load_notes(path)`** — lista notatek z pliku w kolejności linii: każda bez białych znaków na brzegach,
   a puste linie (także z samych spacji) pominięte. Pusty plik → `[]`. Ostatnia linia może nie mieć `"\n"`.
   Brak pliku → `FileNotFoundError` (zgłosi go samo `open()`).
3. **`add_note(path, note)`** — dopisuje jedną notatkę na końcu pliku, z `"\n"` na końcu; plik, którego nie ma,
   zostaje utworzony. Jeśli plik nie jest pusty i nie kończy się znakiem `"\n"`, najpierw dopisz `"\n"`, żeby
   notatki się nie skleiły: plik `"pierwsza"` po `add_note(path, "druga")` → `"pierwsza\ndruga\n"`.
   Zła notatka → `TypeError` albo `ValueError` jak w `check_note` — i wtedy plik nie może ani powstać, ani się zmienić.
4. **`search_notes(path, phrase)`** — lista krotek `(numer_linii, notatka)` dla notatek, które zawierają `phrase`,
   bez względu na wielkość liter. Linie numeruj od 1, licząc też puste; notatka w wyniku jest bez białych znaków
   na brzegach. Dla pliku `"Kupić mleko\n\nzadzwonić do mamy\nmleko owsiane?\nKUPIĆ CHLEB\n"`:
   - `search_notes(path, "mleko")` → `[(1, "Kupić mleko"), (4, "mleko owsiane?")]`,
   - `search_notes(path, "kupić")` → `[(1, "Kupić mleko"), (5, "KUPIĆ CHLEB")]`,
   - `search_notes(path, "pomidory")` → `[]`.

   Pusta fraza (`""`, `"   "`) → `ValueError`; fraza inna niż napis → `TypeError`; brak pliku → `FileNotFoundError`.
