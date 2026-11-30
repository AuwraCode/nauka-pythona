# Pliki CSV

CSV (*comma-separated values*) to tabela zapisana w pliku tekstowym: pierwsza linia to nagłówek z nazwami
kolumn, każda następna — jeden wiersz, a wartości rozdziela przecinek. W tym formacie eksportują dane
arkusze kalkulacyjne, banki, sklepy internetowe i bazy danych:

```
title,author,year
Lalka,Bolesław Prus,1890
"Pan Tadeusz, czyli ostatni zajazd na Litwie",Adam Mickiewicz,1834
Solaris,Stanisław Lem,1961
```

## Dlaczego nie `split(",")`

Wygląda na to, że wystarczy podzielić linię po przecinkach. Ale wartość może sama zawierać przecinek —
wtedy CSV bierze ją w cudzysłów, a `split()` o tym nie wie:

```python
line = (
    '"Pan Tadeusz, czyli ostatni zajazd na Litwie",Adam Mickiewicz,1834'
)
line.split(",")
# ['"Pan Tadeusz', ' czyli ostatni zajazd na Litwie"',
#  'Adam Mickiewicz', '1834'] — 4 pola zamiast 3
```

Reguł jest więcej: cudzysłów wewnątrz wartości zapisuje się podwójnie (`"Opowieść ""wigilijna"""`), a pole
w cudzysłowie może zawierać nawet znak nowej linii. Moduł `csv` z biblioteki standardowej zna je wszystkie.

## `csv.reader` i `newline=""`

```python
import csv
from pathlib import Path

with open(Path("ksiazki.csv"), encoding="utf-8", newline="") as file:
    for row in csv.reader(file):
        print(row)
# ['title', 'author', 'year']
# ['Lalka', 'Bolesław Prus', '1890']
# ['Pan Tadeusz, czyli ostatni zajazd na Litwie',
#  'Adam Mickiewicz', '1834']
# ['Solaris', 'Stanisław Lem', '1961']
```

`csv.reader` dostaje otwarty plik i oddaje każdy wiersz jako listę napisów — z cudzysłowami już obsłużonymi.

`newline=""` wyłącza zamianę końców linii, którą Python robi w trybie tekstowym — tym zajmuje się moduł `csv`.
Przy odczycie chroni to wartości z `"\n"` w środku, a przy zapisie zapobiega pustym liniom co drugi wiersz
na Windowsie. Zasada jest prosta: plik CSV zawsze otwieraj z `encoding="utf-8"` i `newline=""`.

## `csv.DictReader` — wiersze jako słowniki

Odwoływanie się do kolumn przez indeksy (`row[2]`) jest nieczytelne i psuje się, gdy ktoś zmieni kolejność
kolumn. `DictReader` czyta nagłówek sam i każdy następny wiersz oddaje jako słownik:

```python
with open(Path("ksiazki.csv"), encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)
    print(reader.fieldnames)   # ['title', 'author', 'year']
    for row in reader:
        print(row)
```

| linia pliku | `row` |
|---|---|
| `title,author,year` | — to nagłówek, trafia do `reader.fieldnames` |
| `Lalka,Bolesław Prus,1890` | `{'title': 'Lalka', 'author': 'Bolesław Prus', 'year': '1890'}` |
| `"Pan Tadeusz, czyli…",Adam Mickiewicz,1834` | `{'title': 'Pan Tadeusz, czyli…', 'author': 'Adam Mickiewicz', 'year': '1834'}` |
| `Solaris,Stanisław Lem,1961` | `{'title': 'Solaris', 'author': 'Stanisław Lem', 'year': '1961'}` |

Zwróć uwagę na `'1890'` w cudzysłowie: **wszystkie wartości z CSV to napisy**. Liczby trzeba zamienić samodzielnie —
`int(row["year"])` albo `float(...)` — a te funkcje same zgłoszą `ValueError`, gdy w pliku stoi coś,
co liczbą nie jest.

Dwa przypadki brzegowe:

- pusty plik (bez nagłówka): `reader.fieldnames` to `None`, a pętla nie wykona się ani razu,
- sam nagłówek: `fieldnames` jest listą nazw, ale wierszy brak.

Brakującą kolumnę wykryjesz, sprawdzając nagłówek, zanim zaczniesz czytać wiersze:

```python
if reader.fieldnames is None or "year" not in reader.fieldnames:
    raise ValueError("w pliku brakuje kolumny year")
```

## Zapis: `csv.DictWriter`

```python
books = [
    {"title": "Lalka", "year": 1890},
    {"title": "Pan Tadeusz, czyli ostatni zajazd na Litwie",
     "year": 1834},
    {"title": 'Opowieść "wigilijna"', "year": 1843},
]
with open(
    Path("wybrane.csv"), "w", encoding="utf-8", newline=""
) as file:
    writer = csv.DictWriter(file, fieldnames=["title", "year"])
    writer.writeheader()       # linia z nazwami kolumn
    writer.writerows(books)    # albo writer.writerow(book) w pętli
```

Plik `wybrane.csv`:

```
title,year
Lalka,1890
"Pan Tadeusz, czyli ostatni zajazd na Litwie",1834
"Opowieść ""wigilijna""",1843
```

`DictWriter` sam dodał cudzysłowy tam, gdzie były potrzebne, a liczby zamienił na napisy przez `str()`.
Właśnie dlatego kwoty formatuj samodzielnie: `str(4.5)` to `'4.5'`, a `f"{4.5:.2f}"` to `'4.50'`.
Moduł `csv` kończy linie sekwencją `"\r\n"` (tak każe standard CSV); `read_text()` pokaże je jako zwykłe `"\n"`.

`fieldnames` wyznacza kolumny i ich kolejność. Słownik z kluczem spoza `fieldnames` kończy się błędem
`ValueError: dict contains fields not in fieldnames: 'author'` (chyba że podasz `extrasaction="ignore"`),
a brakujący klucz daje puste pole: `{"title": "Solaris"}` → `Solaris,`.

## Średnik i przecinek dziesiętny

Polski Excel zapisuje CSV ze średnikami, bo przecinek służy u nas do ułamków (`39,90`). Separator
ustawisz argumentem `delimiter`, a przecinek dziesiętny zamienisz na kropkę jak w lekcji o konwersjach:

```python
# plik: title;price
#       Lalka;39,90
with open(Path("excel.csv"), encoding="utf-8", newline="") as file:
    for row in csv.DictReader(file, delimiter=";"):
        price = float(row["price"].replace(",", "."))   # 39.9
```

## Oddziel czytanie od liczenia

Kod z plikami najłatwiej pisać i testować w trzech warstwach:

1. **odczyt** — funkcja zamienia plik na listę słowników z właściwymi typami,
2. **obliczenia** — zwykła funkcja na listach i słownikach, bez żadnych plików,
3. **zapis** — funkcja zamienia wynik obliczeń na plik.

Środkową warstwę sprawdzisz w testach bez tworzenia plików, a błąd w danych wyjdzie już przy odczycie,
zanim cokolwiek zostanie zapisane. Do sortowania po kilku kryteriach przyda się krotka w `key` —
minus przed liczbą odwraca kolejność:

```python
rows = [{"title": "Lalka", "year": 1890},
        {"title": "Solaris", "year": 1961},
        {"title": "Faraon", "year": 1890}]
sorted(rows, key=lambda row: (-row["year"], row["title"]))
# Solaris (1961), potem Faraon i Lalka (1890, alfabetycznie)
```

## Typowe błędy

**`split(",")` zamiast modułu `csv`** — rozsypuje się na pierwszym przecinku w cudzysłowie:

```python
# ❌ '"Pan Tadeusz' i ' czyli…"' jako dwa pola
fields = line.split(",")
# ✅ ['Pan Tadeusz, czyli ostatni zajazd na Litwie',
#    'Adam Mickiewicz', '1834']
fields = next(csv.reader([line]))
```

**Brak `newline=""`** — na Windowsie zapis daje pustą linię po każdym wierszu, a odczyt może pociąć wartości:

```python
# ❌
open(path, "w", encoding="utf-8")
# ✅ przy odczycie tak samo
open(path, "w", encoding="utf-8", newline="")
```

**Liczby z CSV używane jak liczby** — to wciąż napisy:

```python
pages = row["pages"] * 2        # ❌ '320' * 2 to '320320'
pages = int(row["pages"]) * 2   # ✅ 640
```

**Zły separator** — plik ze średnikami czytany domyślnym przecinkiem daje jedną zlepioną kolumnę:

```python
# ❌ {'title;price': 'Lalka;39', None: ['90']}
csv.DictReader(file)
# ✅ {'title': 'Lalka', 'price': '39,90'}
csv.DictReader(file, delimiter=";")
```

**Zapomniany `writeheader()`** — plik nie ma nagłówka, więc `DictReader` weźmie za nagłówek pierwszy wiersz danych:

```python
writer = csv.DictWriter(file, fieldnames=["title", "year"])
# ❌ po odczycie: [{'Lalka': 'Pan Tadeusz…', '1890': '1834'}, ...]
writer.writerows(books)
# ✅ najpierw nagłówek,
writer.writeheader()
# potem wiersze
writer.writerows(books)
```

## Zadanie: raport sprzedaży

Sklep eksportuje sprzedaż do pliku CSV. Przykładowy plik `sprzedaz.csv` (z niego korzystają testy):

```
product,quantity,price
Chleb,2,4.50
"Ser żółty, plastry",1,7.99
  Bułka  ,4,0.50
Chleb,1,4.50
"Sok ""Tymbark""",2,3.49
Masło,3,6.20
```

Pliki otwieraj z `encoding="utf-8"` i `newline=""`.

1. **`read_sales(path, delimiter=",")`** — wczytuje plik przez `csv.DictReader` i zwraca listę słowników
   w kolejności wierszy, każdy z dokładnie trzema kluczami:
   - `"product"` — napis bez spacji na brzegach (`"  Bułka  "` → `"Bułka"`),
   - `"quantity"` — `int`,
   - `"price"` — `float`; cena może mieć przecinek dziesiętny (`"4,50"` → `4.5`).

   Dla przykładowego pliku pierwszy słownik to `{"product": "Chleb", "quantity": 2, "price": 4.5}`,
   a piąty — `{"product": 'Sok "Tymbark"', "quantity": 2, "price": 3.49}`.
   - Kolejność kolumn w pliku jest dowolna, a dodatkowe kolumny (np. `category`) pomijasz.
   - `delimiter` przekaż do `DictReader` — eksport z Excela to `read_sales(path, ";")`.
   - Pusty plik albo sam nagłówek → `[]`.
   - Nagłówek bez którejś z kolumn `product`, `quantity`, `price` → `ValueError` (dotyczy też pliku
     bez nagłówka — wtedy za nagłówek robi pierwszy wiersz danych).
   - Wartość, która nie jest liczbą właściwego typu (`"dwa"`, `"2.5"` jako ilość, pusta) → `ValueError`
     (zgłoszą go same `int()` i `float()`).
   - `path` inne niż `Path` → `TypeError`; brak pliku → `FileNotFoundError`.
2. **`summarize(sales)`** — dostaje listę w formacie z `read_sales` i zwraca listę krotek
   `(product, łączna_ilość, przychód)` — po jednej na produkt. Przychód to suma `quantity * price`
   zaokrąglona funkcją `round(..., 2)`. Kolejność: od największego przychodu, a przy remisie alfabetycznie
   po nazwie. Dla przykładowego pliku:
   `[("Masło", 3, 18.6), ("Chleb", 3, 13.5), ("Ser żółty, plastry", 1, 7.99), ('Sok "Tymbark"', 2, 6.98), ("Bułka", 4, 2.0)]`.
   Pusta lista → `[]`; dla `None` Python sam zgłosi `TypeError` przy próbie iteracji.
3. **`write_report(path, sales)`** — zapisuje raport przez `csv.DictWriter` z kolumnami
   `product,quantity,revenue` (najpierw nagłówek), wiersze w kolejności z `summarize`, przychód zawsze
   z dwoma miejscami po przecinku (`"2.00"`). Nadpisuje istniejący plik i zwraca liczbę wierszy z danymi
   (bez nagłówka). Dla przykładowego pliku zwraca `5`, a raport wygląda tak:

   ```
   product,quantity,revenue
   Masło,3,18.60
   Chleb,3,13.50
   "Ser żółty, plastry",1,7.99
   "Sok ""Tymbark""",2,6.98
   Bułka,4,2.00
   ```

   Pusta lista → sam nagłówek i wynik `0`. `path` inne niż `Path` → `TypeError`.
