# Mini-projekt: walidator PESEL

PESEL to 11-cyfrowy numer identyfikacyjny. Zakodowano w nim datę urodzenia i płeć, a ostatnia cyfra
jest cyfrą kontrolną, która wyłapuje literówki. Ten mini-projekt łączy wszystko z modułu: typy,
warunki, pętle i napisy.

## Budowa numeru

Na przykładzie `44051401359`:

| cyfry | znaczenie |
|---|---|
| `44` | rok urodzenia (dwie ostatnie cyfry) |
| `05` | miesiąc urodzenia z zakodowanym stuleciem |
| `14` | dzień urodzenia |
| `0135` | numer serii; jego **ostatnia** cyfra (10. cyfra PESEL-u) to płeć: parzysta — kobieta, nieparzysta — mężczyzna |
| `9` | cyfra kontrolna |

## Dlaczego napis, a nie liczba

PESEL osoby urodzonej w 2005 roku zaczyna się od zera. Zamiana na liczbę gubi to zero:

```python
int("05230312345")         # 5230312345 — 10 cyfr zamiast 11
len(str(5230312345))       # 10
```

Dlatego numer trzymasz jako napis, a na liczby zamieniasz tylko pojedyncze fragmenty.

## Wycinki numeru — krok po kroku

Dla `pesel = "44051401359"`:

| wycinek | wynik | po `int(...)` |
|---|---|---|
| `pesel[0:2]` | `'44'` | `44` |
| `pesel[2:4]` | `'05'` | `5` |
| `pesel[4:6]` | `'14'` | `14` |
| `pesel[9]` | `'5'` | `5` |
| `pesel[10]` | `'9'` | `9` |

Pamiętaj: wycinek `[2:4]` to indeksy 2 i 3 — **dwa** znaki, bo koniec nie wchodzi do wyniku.

## Stulecie w miesiącu

Do numeru miesiąca dodaje się wartość zależną od stulecia:

| rok urodzenia | dodatek | miesiące w numerze |
|---|---|---|
| 1800–1899 | +80 | 81–92 |
| 1900–1999 | +0 | 01–12 |
| 2000–2099 | +20 | 21–32 |
| 2100–2199 | +40 | 41–52 |
| 2200–2299 | +60 | 61–72 |

Osoba urodzona 3 marca 2005 roku ma więc na początku numeru `05 23 03`: miesiąc 3 + 20 = 23.
Żeby odczytać prawdziwy miesiąc, sprawdzasz po kolei dodatki — ten, po odjęciu którego wychodzi
liczba od 1 do 12, wskazuje stulecie.

## Cyfra kontrolna — krok po kroku

Pierwsze 10 cyfr mnożysz kolejno przez wagi `1, 3, 7, 9, 1, 3, 7, 9, 1, 3` i sumujesz iloczyny.
Cyfra kontrolna to `(10 - suma % 10) % 10`.

Dla `44051401359`: 4·1 + 4·3 + 0·7 + 5·9 + 1·1 + 4·3 + 0·7 + 1·9 + 3·1 + 5·3 = 101,
więc cyfra kontrolna to (10 − 1) % 10 = 9 — zgadza się z ostatnią cyfrą numeru.

Po co drugie `% 10`? Gdy suma kończy się zerem (np. 90), `10 - 0` daje `10`, a cyfra kontrolna
musi być jedną cyfrą — drugie `% 10` zamienia `10` na `0`.

Sumę ważoną policzysz pętlą po indeksach — ten sam wzorzec na innych danych:

```python
digits = [1, 2, 3]
weights = [2, 1, 3]
total = 0
for i in range(len(digits)):
    total += digits[i] * weights[i]
# total == 1·2 + 2·1 + 3·3 == 13
```

## Jak podejść do większego zadania

1. **Podziel je na małe funkcje pomocnicze**, np. „policz cyfrę kontrolną” i „odczytaj datę”.
   Każdą da się przetestować osobno.
2. **Zacznij od walidacji**: najpierw upewnij się, że numer ma dobry format, dopiero potem go dekoduj.
3. **Wykorzystuj gotowe funkcje**: `pesel_gender` i `pesel_birth_date` mogą zacząć od wywołania
   `is_valid_pesel` — nie powtarzaj tych samych sprawdzeń trzy razy.

## Typowe błędy

**Za krótki wycinek** — koniec wycinka nie wchodzi do wyniku:

```python
pesel[2:3]    # ❌ '0' — tylko jedna cyfra miesiąca
pesel[2:4]    # ✅ '05'
```

**Mnożenie znaku zamiast cyfry** — znak razy liczba to powtórzenie napisu:

```python
"4" * 3          # ❌ '444'
int("4") * 3     # ✅ 12
```

**Sprawdzanie miesiąca przed odjęciem dodatku** — zakodowany miesiąc może być większy niż 12:

```python
# marzec, urodzenie w latach 2000–2099 (dodatek 20)
month = 23
# ❌ False — poprawny miesiąc wygląda na błędny
print(1 <= month <= 12)
# ✅ True
print(1 <= month - 20 <= 12)
```

**Brak drugiego `% 10`** — gdy suma kończy się zerem, `10 - 0` daje `10`, a to nie jest cyfra:

```python
total = 30
print(10 - total % 10)          # ❌ 10
print((10 - total % 10) % 10)   # ✅ 0
```

**`int(pesel)` na całym numerze** — liczba nie przechowuje wiodących zer, napis tak:

```python
pesel = "05230312345"
print(int(pesel))     # ❌ 5230312345
print(pesel[0:2])     # ✅ 05
```

## Zadanie

PESEL przekazujemy jako **napis** — numer może zaczynać się od zera (np. u osób urodzonych w 2000 roku),
a `int` by to zero zgubił. Każda z poniższych funkcji dla argumentu innego niż `str` zgłasza `TypeError`.

1. **`is_valid_pesel(pesel)`** — `True`, jeśli numer:
   - ma dokładnie 11 znaków i wszystkie są cyframi,
   - ma poprawną cyfrę kontrolną,
   - zawiera poprawny miesiąc (po odjęciu dodatku stulecia wychodzi 1–12) i dzień z zakresu 1–31.

   W każdym innym przypadku — także dla pustego napisu — `False`.
2. **`pesel_gender(pesel)`** — `"F"` (kobieta) albo `"M"` (mężczyzna). Dla niepoprawnego numeru zgłoś `ValueError`.
3. **`pesel_birth_date(pesel)`** — data urodzenia jako napis `"RRRR-MM-DD"`, np. `"1944-05-14"`.
   Dla niepoprawnego numeru zgłoś `ValueError`.

Podziel pracę na małe funkcje pomocnicze, np. liczącą cyfrę kontrolną albo dekodującą rok
i miesiąc — będzie łatwiej. Testy sprawdzają tylko trzy funkcje z listy, więc pomocnicze możesz
nazwać, jak chcesz.
