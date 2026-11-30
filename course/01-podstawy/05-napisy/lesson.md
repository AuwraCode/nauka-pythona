# Napisy i ich metody

Napis (`str`) to ciąg znaków. Każdy znak ma swój numer — indeks. Liczysz od zera od lewej
albo od `-1` od prawej:

```
 P   y   t   h   o   n
 0   1   2   3   4   5
-6  -5  -4  -3  -2  -1
```

```python
word = "Python"
word[0]       # 'P'
word[-1]      # 'n'
len(word)     # 6 — ostatni indeks to zawsze len(word) - 1
```

## Wycinki — krok po kroku

Wycinek `word[start:stop]` bierze znaki od `start` **do `stop`, bez niego** — tak samo jak `range`:

```python
word[1:4]     # 'yth' — indeksy 1, 2, 3
word[:2]      # 'Py'  — od początku
word[2:]      # 'thon' — do końca
word[-3:]     # 'hon' — trzy ostatnie znaki
word[::2]     # 'Pto' — co drugi znak (krok 2)
word[::-1]    # 'nohtyP' — krok -1 odwraca napis
```

Wycinki są wyrozumiałe: `word[2:100]` nie zgłosi błędu, tylko zwróci tyle, ile jest. Za to pojedynczy
indeks spoza zakresu (`word[10]`) kończy się `IndexError`.

## Napisy są niezmienne

Nie da się zmienić znaku w istniejącym napisie: `word[0] = "J"` to błąd. Metody nie zmieniają
napisu — zwracają **nowy**, który trzeba gdzieś zapisać:

```python
name = "ala"
name.upper()          # zwraca 'ALA', ale name nadal to 'ala'
name = name.upper()   # dopiero teraz name to 'ALA'
```

## Najważniejsze metody

```python
"  Ala ma kota  ".strip()      # 'Ala ma kota' — bez spacji na brzegach
"Ala".lower(), "Ala".upper()   # ('ala', 'ALA')
"jan kowalski".title()         # 'Jan Kowalski'
"a-b-c".replace("-", "")       # 'abc'
"-".join(["a", "b", "c"])      # 'a-b-c'
"kot" in "Ala ma kota"         # True
"python".startswith("py")      # True
"banan".count("a")             # 2
```

## `split()` — z argumentem i bez

`split()` dzieli napis na listę kawałków. Ta sama metoda zachowuje się inaczej z argumentem
i bez niego:

```python
text = "  jan   kowalski "
text.split()
# ['jan', 'kowalski'] — dowolne białe znaki, puste kawałki pominięte
text.split(" ")
# ['', '', 'jan', '', '', 'kowalski', ''] — dzieli dosłownie
# po każdej spacji
"".split()
# [] — pusty napis to pusta lista
```

Do dzielenia tekstu na słowa prawie zawsze chcesz `split()` bez argumentu. `join()` robi
odwrotność: `" ".join(["jan", "kowalski"])` daje `'jan kowalski'`.

## Znak po znaku

Po napisie można iterować jak po liście. Metody `isdigit()` (cyfra), `isalpha()` (litera)
i `isalnum()` (litera lub cyfra) sprawdzają rodzaj znaku — również polskie litery:

```python
text = "Zażółć 2 razy!"
letters = ""
for char in text:
    if char.isalpha():
        letters += char
# letters == 'Zażółćrazy'
```

Doklejanie przez `+=` w pętli jest w porządku dla krótkich tekstów; przy długich szybciej jest
zbierać kawałki w liście i na końcu połączyć je przez `"".join(parts)`.

## Typowe błędy

**Metoda bez przypisania** — napisy są niezmienne, więc metoda zwraca nowy napis, a stary zostaje:

```python
text = "  hej  "
text.strip()           # ❌ text nadal ma spacje
text = text.strip()    # ✅
```

**Indeks pustego napisu** — pusty napis nie ma pierwszego znaku. Wycinek nie zgłasza błędu,
najwyżej jest pusty:

```python
word = ""
word[0]       # ❌ IndexError: string index out of range
word[:1]      # ✅ ''
```

**`split(" ")` zamiast `split()`** — przy podwójnych spacjach `split(" ")` zwraca puste kawałki:

```python
"ala  ma kota".split(" ")   # ❌ ['ala', '', 'ma', 'kota']
"ala  ma kota".split()      # ✅ ['ala', 'ma', 'kota']
```

**Porównanie bez ujednolicenia wielkości liter** — dla Pythona `K` i `k` to różne znaki:

```python
"Kot" == "kot"                  # ❌ False
"Kot".lower() == "kot".lower()  # ✅ True
```

**Ostatni znak przez `len`** — indeksy idą od `0` do `len(word) - 1`:

```python
word = "kot"
word[len(word)]    # ❌ IndexError
word[-1]           # ✅ 't'
```

## Zadanie

Napisz trzy funkcje. Każda przyjmuje napis — dla innego typu (np. `None`, liczba, lista) zgłoś `TypeError`.

1. **`initials(full_name)`** — inicjały wielkimi literami, każda z kropką: `"jan maria kowalski"` → `"J.M.K."`.
   Nadmiarowe spacje nie przeszkadzają: `"  anna   nowak "` → `"A.N."`. Pusty napis → `""`.
2. **`is_palindrome(text)`** — `True`, jeśli tekst czytany wspak jest taki sam. Ignoruj wielkość liter
   i wszystko, co nie jest literą ani cyfrą: `"Kobyła ma mały bok"` → `True`, `"Python"` → `False`.
   Pusty napis (albo same znaki interpunkcyjne) → `True`.
3. **`mask_card_number(number)`** — zamaskuj numer karty: każdą cyfrę poza **czterema ostatnimi cyframi**
   zamień na `*`, a pozostałe znaki (spacje, myślniki) zostaw bez zmian:
   `"1234 5678 9012 3456"` → `"**** **** **** 3456"`, `"1234-5678-9012-3456"` → `"****-****-****-3456"`.
   Numer, który ma najwyżej 4 cyfry, zostaje bez zmian. Liczba zamiast napisu (`1234567890123456`)
   → `TypeError` — numer karty to napis, bo może zaczynać się od zera.
