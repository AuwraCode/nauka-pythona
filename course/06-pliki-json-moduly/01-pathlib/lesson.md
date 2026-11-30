# Ścieżki i pathlib

Programy ciągle pracują z plikami: wczytują dane, zapisują raporty, przeglądają foldery.
Zanim cokolwiek otworzysz, trzeba wskazać, **gdzie** to leży — czyli podać ścieżkę. W Pythonie
służy do tego klasa `Path` z modułu `pathlib` (biblioteka standardowa, nic nie trzeba instalować).

## Obiekt `Path` i operator `/`

```python
from pathlib import Path

folder = Path("dane")
# operator / dokleja kolejne części ścieżki
report = folder / "2026" / "raport.csv"
# dane/2026/raport.csv  (na Windowsie: dane\2026\raport.csv)
print(report)
```

Operator `/` sam wstawia separator właściwy dla systemu: `/` na macOS i Linuksie, `\` na Windowsie.
Dzięki temu ten sam kod działa wszędzie — pod warunkiem, że nie sklejasz ścieżek z napisów.
Z `Path` nie działa też `+`: `Path("dane") + "/raport.csv"` kończy się błędem `TypeError`.

```python
Path.cwd()          # bieżący katalog roboczy, np. /home/ala/projekt
Path.home()         # katalog domowy, np. /home/ala albo C:\Users\Ala
str(report)
# 'dane/2026/raport.csv' — napis z separatorem systemu
# (na Windowsie z \)
report.as_posix()   # 'dane/2026/raport.csv' — zawsze z ukośnikami /
```

W konsoli ścieżka wyświetla się jako `PosixPath('dane/2026/raport.csv')` na macOS i Linuksie albo
`WindowsPath('dane/2026/raport.csv')` na Windowsie. To ten sam `Path`, tylko w wersji dla danego systemu —
w przykładach poniżej zapisujemy go krótko jako `Path('...')`.
Dwie ścieżki zbudowane z tych samych części są równe: `Path("dane", "2026") == Path("dane") / "2026"` → `True`.

## Części ścieżki

Weź `path = Path("raporty") / "2024" / "styczen.tar.gz"`:

| wyrażenie | wynik | co to jest |
|---|---|---|
| `path.name` | `'styczen.tar.gz'` | nazwa z rozszerzeniem |
| `path.stem` | `'styczen.tar'` | nazwa bez **ostatniego** rozszerzenia |
| `path.suffix` | `'.gz'` | ostatnie rozszerzenie, razem z kropką |
| `path.suffixes` | `['.tar', '.gz']` | wszystkie rozszerzenia |
| `path.parent` | `Path('raporty/2024')` | folder, w którym leży |
| `path.parts` | `('raporty', '2024', 'styczen.tar.gz')` | wszystkie części po kolei |

Pliki bez rozszerzenia mają `suffix` równy `''`. Dotyczy to też nazw zaczynających się od kropki:
`Path("Makefile").suffix` → `''` i `Path(".gitignore").suffix` → `''` (dla Pythona `.gitignore` to sama nazwa).

`Path` nie zmienia się w miejscu — metody `with_...` tworzą **nową** ścieżkę z podmienioną częścią:

```python
path = Path("raport.txt")
path.with_suffix(".md")          # Path('raport.md')
path.with_stem("raport_stary")   # Path('raport_stary.txt')
path.with_name("dane.csv")       # Path('dane.csv')
```

## Co naprawdę jest na dysku

Sam obiekt `Path` to tylko adres — może wskazywać miejsce, w którym nic nie ma. Foldery i pliki
tworzą dopiero metody, które naprawdę coś zapisują na dysku:

```python
(Path("projekt") / "zdjecia").mkdir(parents=True, exist_ok=True)
# pusty plik
(Path("projekt") / "zdjecia" / "las.jpg").touch()
notes = Path("projekt") / "notatki.txt"
# plik z tekstem (więcej w następnej lekcji)
notes.write_text("kupić mleko", encoding="utf-8")
# 12 — rozmiar w bajtach
notes.stat().st_size
```

`parents=True` tworzy po drodze brakujące foldery, a `exist_ok=True` nie zgłasza błędu, gdy folder już jest.
Rozmiar to **bajty**, nie znaki: `"kupić mleko"` ma 11 znaków, ale 12 bajtów, bo `ć` w UTF-8 zajmuje dwa.

Co leży pod daną ścieżką, sprawdzisz metodami, które pytają system plików:

```python
notes.exists()          # True  — coś tam jest (plik albo folder)
notes.is_file()         # True  — i jest to plik
notes.is_dir()          # False — a nie folder
Path("brak").is_dir()
# False — dla nieistniejącej ścieżki is_file() i is_dir() też dają False
```

## Zawartość folderu: `iterdir()`

Przykłady poniżej działają na takim drzewie:

```
projekt/
├── notatki.txt
├── raport.pdf
└── zdjecia/
    ├── MORZE.JPG
    └── las.jpg
```

`iterdir()` oddaje po kolei wszystko, co leży **bezpośrednio** w folderze — pliki i podfoldery, ale bez
zaglądania do środka podfolderów. Kolejność zależy od systemu plików i bywa przypadkowa, dlatego wynik
prawie zawsze się sortuje:

```python
folder = Path("projekt")
for path in sorted(folder.iterdir()):
    print(path, path.is_file())
# projekt/notatki.txt True
# projekt/raport.pdf True
# projekt/zdjecia False
```

Lista samych nazw plików — krok po kroku:

```python
names = sorted(
    [path.name for path in folder.iterdir() if path.is_file()]
)
# ['notatki.txt', 'raport.pdf']
```

| `path` z `iterdir()` | `path.is_file()` | trafia do listy |
|---|---|---|
| `projekt/notatki.txt` | `True` | `'notatki.txt'` |
| `projekt/zdjecia` | `False` | — (to folder) |
| `projekt/raport.pdf` | `True` | `'raport.pdf'` |

Na końcu `sorted()` układa nazwy alfabetycznie — niezależnie od tego, w jakiej kolejności oddał je system.

`iterdir()` na nieistniejącym folderze zgłasza `FileNotFoundError`, a na pliku — `NotADirectoryError`.

## Szukanie plików: `glob()` i `rglob()`

Wzorzec `glob` to prosta maska nazwy: `*` oznacza dowolny ciąg znaków, `?` — jeden znak, `[abc]` — jeden z wymienionych.

```python
sorted(folder.glob("*.txt"))
# [Path('projekt/notatki.txt')] — tylko w folderze projekt
sorted(folder.rglob("*.jpg"))
# [Path('projekt/zdjecia/las.jpg')] — także w podfolderach
# (o MORZE.JPG niżej)
sorted(folder.rglob("*"))
# wszystko: 4 pliki i folder zdjecia
```

Na co uważać:

- Do wzorca pasują też **foldery**: `folder.glob("z*")` znajdzie folder `zdjecia`. Gdy chodzi o pliki,
  dodaj warunek `path.is_file()`.
- Wielkość liter: na macOS i Linuksie `rglob("*.jpg")` nie znajdzie `MORZE.JPG`, a na Windowsie znajdzie.
  Gdy wielkość liter nie ma mieć znaczenia, porównuj samodzielnie: `path.suffix.lower() == ".jpg"`.
- Na nieistniejącym folderze `glob()` i `rglob()` **nie zgłaszają błędu** — po prostu nic nie znajdują.
- Wyniki przychodzą po kolei, w miarę przeszukiwania (o takich obiektach więcej w lekcji o generatorach),
  więc żeby mieć listę, otocz je `sorted()` albo `list()`.

## Ścieżka względna: `relative_to()`

Ścieżki z `rglob()` zaczynają się od przeszukiwanego folderu: `projekt/zdjecia/las.jpg`. Zwykle interesuje
nas tylko to, co jest **wewnątrz** folderu — wtedy obcinasz początek metodą `relative_to()`:

```python
photo = Path("projekt") / "zdjecia" / "las.jpg"
photo.relative_to(Path("projekt"))   # Path('zdjecia/las.jpg')
```

| krok | wartość |
|---|---|
| ścieżka z `rglob("*.jpg")` | `Path('projekt/zdjecia/las.jpg')` |
| folder bazowy | `Path('projekt')` |
| `relative_to(...)` obcina wspólny początek | `Path('zdjecia/las.jpg')` |

Gdy ścieżka nie leży wewnątrz folderu bazowego, `relative_to()` zgłasza `ValueError`.

## Błędy plikowe

Python ma osobne wyjątki na typowe kłopoty z plikami — wszystkie dziedziczą po `OSError`:

| sytuacja | wyjątek |
|---|---|
| coś, czego szukasz, nie istnieje (`iterdir()`, otwieranie pliku) | `FileNotFoundError` |
| plik potraktowany jak folder (`iterdir()` na pliku) | `NotADirectoryError` |
| folder potraktowany jak plik (otwarcie folderu do odczytu) | `IsADirectoryError` (na Windowsie `PermissionError`) |
| tworzysz coś, co już jest (`mkdir()` bez `exist_ok=True`) | `FileExistsError` |

Funkcje w zadaniach tego modułu kursu przyjmują obiekty `Path` i na początku sprawdzają argument. Przykład funkcji
pomocniczej, która pilnuje, żeby ścieżka wskazywała istniejący **plik**:

```python
def check_file(path):
    """Zgłasza błąd, jeśli path nie wskazuje istniejącego pliku."""
    if not isinstance(path, Path):
        raise TypeError(
            "path musi być obiektem Path, "
            f"a jest typu {type(path).__name__}"
        )
    if not path.exists():
        raise FileNotFoundError(f"nie ma pliku {path}")
    if path.is_dir():
        raise IsADirectoryError(f"{path} to folder, a nie plik")
```

Kolejność warunków ma znaczenie: najpierw typ (na napisie nie ma metody `exists()`), potem istnienie,
a na końcu rodzaj — bo dla nieistniejącej ścieżki `is_dir()` i `is_file()` zwracają po prostu `False`.

## Typowe błędy

**Sklejanie ścieżek z napisów** — separator zależy od systemu, a `+` z `Path` w ogóle nie działa:

```python
# ❌ na macOS i Linuksie to jedna nazwa z \ w środku
path = "dane" + "\\" + "raport.csv"
# ❌ TypeError
path = Path("dane") + "raport.csv"
# ✅ działa na każdym systemie
path = Path("dane") / "raport.csv"
```

**Liczenie na kolejność `iterdir()`** — system plików oddaje wpisy w dowolnej kolejności, na każdym komputerze innej:

```python
# ❌ kolejność przypadkowa
names = [path.name for path in folder.iterdir()]
# ✅ zawsze alfabetycznie
names = sorted([path.name for path in folder.iterdir()])
```

**`rglob("*")` liczy też foldery** — do wzorca pasują wszystkie nazwy, nie tylko pliki:

```python
# ❌ dla drzewa wyżej: 5 (z folderem zdjecia)
count = len(list(folder.rglob("*")))
# ✅ 4
count = len([path for path in folder.rglob("*") if path.is_file()])
```

**Rozszerzenie porównywane bez `lower()`** — `MORZE.JPG` to też zdjęcie:

```python
# ❌ False dla MORZE.JPG
is_photo = path.suffix == ".jpg"
# ✅ True dla las.jpg i MORZE.JPG
is_photo = path.suffix.lower() == ".jpg"
```

**Szukanie bez sprawdzenia, czy folder istnieje** — literówka w nazwie daje cichą pustą listę zamiast błędu:

```python
# ❌ [] — i nie wiadomo, że folderu nie ma
photos = list(Path("zdjecja").rglob("*.jpg"))
# ✅ błąd od razu wskazuje problem
folder = Path("zdjecja")
if not folder.exists():
    raise FileNotFoundError(f"nie ma folderu {folder}")
```

## Zadanie: porządki w folderze

Napisz funkcję pomocniczą i trzy funkcje, które pomogą zapanować nad folderem z plikami.
Testy budują w katalogu tymczasowym (`tmp_path`) takie drzewo i przekazują funkcjom obiekty `Path`:

```
projekt/
├── .gitignore
├── Makefile
├── ZDJECIE.JPG
├── archiwum.tar.gz
├── notatki.txt
├── plan.txt
├── raport.pdf
├── kopia.txt/        <- folder, choć nazwą udaje plik
│   └── notatki.txt
├── pusty/            <- pusty folder
└── zdjecia/
    ├── las.jpg
    ├── morze.jpg
    ├── opis.txt
    └── stare/
        └── szkic.txt
```

1. **`check_folder(folder)`** — funkcja pomocnicza; wywołaj ją na początku każdej z trzech pozostałych.
   Zgłasza:
   - `TypeError`, gdy `folder` nie jest obiektem `Path` (np. napis `"projekt"`, `None` albo liczba),
   - `FileNotFoundError`, gdy folder nie istnieje,
   - `NotADirectoryError`, gdy pod tą ścieżką jest plik.

   Testy nie wywołują jej bezpośrednio — sprawdzają, czy te błędy zgłasza każda z pozostałych funkcji.
2. **`list_files(folder, suffix=None)`** — posortowana lista **nazw** (napisów) plików leżących
   bezpośrednio w `folder`. Podfoldery pomiń i nie zaglądaj do ich wnętrza.
   - `list_files(projekt)` → `[".gitignore", "Makefile", "ZDJECIE.JPG", "archiwum.tar.gz", "notatki.txt", "plan.txt", "raport.pdf"]`
     (zwykłe `sorted()` na napisach: kropka i wielkie litery wypadają przed małymi).
   - Z `suffix` zwróć tylko pliki o tym rozszerzeniu, bez względu na wielkość liter:
     `list_files(projekt, ".jpg")` i `list_files(projekt, ".JPG")` → `["ZDJECIE.JPG"]`,
     `list_files(projekt, ".txt")` → `["notatki.txt", "plan.txt"]` (folder `kopia.txt` to nie plik).
     Liczy się ostatnie rozszerzenie: `".gz"` pasuje do `archiwum.tar.gz`.
   - Pusty folder albo brak pasujących plików → `[]`.
   - `suffix`, który jest napisem, ale nie zaczyna się od kropki (`"txt"`, `""`) → `ValueError`;
     `suffix` inny niż napis i `None` (np. `5`, `[".txt"]`) → `TypeError`.
3. **`find_files(folder, pattern)`** — szuka plików pasujących do wzorca `glob` w `folder` **i we wszystkich
   podfolderach**. Zwraca posortowaną listę obiektów `Path` **względnych** wobec `folder`:
   - `find_files(projekt, "*.pdf")` → `[Path("raport.pdf")]`,
   - `find_files(projekt, "notatki.*")` → `[Path("kopia.txt", "notatki.txt"), Path("notatki.txt")]`,
   - `find_files(projekt / "zdjecia", "*.txt")` → `[Path("opis.txt"), Path("stare", "szkic.txt")]`.

   Foldery pasujące do wzorca (np. `kopia.txt` dla `"*.txt"` albo `stare` dla `"s*"`) pomiń.
   Brak trafień → `[]`. Wzorzec, który nie jest napisem (`None`, `5`) → `TypeError` — zgłosi go samo `rglob()`.
4. **`count_by_suffix(folder)`** — słownik: rozszerzenie zapisane małymi literami → liczba plików z tym
   rozszerzeniem, łącznie z plikami w podfolderach (foldery się nie liczą). Pliki bez rozszerzenia
   (`Makefile`, `.gitignore`) liczą się pod kluczem `""`.
   Dla drzewa z testów: `{"": 2, ".gz": 1, ".jpg": 3, ".pdf": 1, ".txt": 5}`. Pusty folder → `{}`.
