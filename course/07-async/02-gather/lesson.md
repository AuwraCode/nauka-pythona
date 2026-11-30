# Wiele zadań naraz: asyncio.gather

W poprzedniej lekcji dwa `await` jedno po drugim trwały tyle, ile oba razem. To strata czasu:
kiedy pierwsze zapytanie czeka na sieć, drugie mogłoby już czekać obok. `asyncio.gather` uruchamia
wiele korutyn **współbieżnie** — wszystkie czekają naraz, a całość trwa mniej więcej tyle, co najdłuższa.

## `gather` — uruchom wszystko i poczekaj na wszystko

```python
import asyncio

async def fetch(name, seconds):
    print(f"start {name}")
    await asyncio.sleep(seconds)
    print(f"koniec {name}")
    return name.upper()

async def main():
    return await asyncio.gather(fetch("a", 0.2), fetch("b", 0.1))

print(asyncio.run(main()))   # ['A', 'B'] — po ok. 0.2 s, a nie 0.3 s
```

Na ekranie: `start a`, `start b`, `koniec b`, `koniec a`, `['A', 'B']`. Krok po kroku:

| czas | co robi pętla zdarzeń |
|---|---|
| 0.0 s | `gather` opakowuje obie korutyny w zadania (*Task*) i usypia `main` do czasu, aż wszystkie się skończą |
| 0.0 s | uruchamia `a`: `start a`, `a` zasypia na 0.2 s i oddaje sterowanie |
| 0.0 s | uruchamia `b`: `start b`, `b` zasypia na 0.1 s |
| 0.1 s | budzi `b`: `koniec b`, wynik `'B'` |
| 0.2 s | budzi `a`: `koniec a`, wynik `'A'` |
| 0.2 s | wszystkie gotowe — `gather` zwraca `['A', 'B']` |

Zwróć uwagę na ostatni wiersz: `b` skończyło się **pierwsze**, a mimo to wynik to `['A', 'B']`.
`gather` zwraca wyniki **w kolejności argumentów**, nie w kolejności zakończenia — nie trzeba ich sortować.

Współbieżność działa dzięki temu, że każda korutyna przy `await asyncio.sleep(...)` oddaje sterowanie.
Pętla zdarzeń ma jeden wątek: przełącza się między korutynami tylko w miejscach `await`.

## Lista korutyn i gwiazdka

Zwykle korutyn jest tyle, ile elementów w liście. Budujesz je w wyrażeniu listowym, a gwiazdka
rozpakowuje listę na osobne argumenty (jak `print(*[1, 2, 3])`):

```python
async def main():
    names = ["x", "y", "z"]
    # trzy obiekty korutyn — nic jeszcze nie działa
    coros = [fetch(name, 0.1) for name in names]
    # dopiero gather je uruchamia
    return await asyncio.gather(*coros)

asyncio.run(main())   # ['X', 'Y', 'Z'] po ok. 0.1 s
```

`await asyncio.gather()` bez żadnych argumentów zwraca po prostu `[]`.

## Po kolei kontra naraz

Czas zmierzysz przez `time.perf_counter()` (sekundy z dużą dokładnością):

```python
import time

async def wait_and_upper(name, seconds):
    await asyncio.sleep(seconds)
    return name.upper()

async def one_by_one(names):
    return [await wait_and_upper(name, 0.1) for name in names]

async def all_at_once(names):
    return await asyncio.gather(
        *(wait_and_upper(name, 0.1) for name in names)
    )

for function in (one_by_one, all_at_once):
    start = time.perf_counter()
    result = asyncio.run(function(["x", "y", "z"]))
    print(function.__name__, result,
          f"{time.perf_counter() - start:.1f} s")

# one_by_one ['X', 'Y', 'Z'] 0.3 s
# all_at_once ['X', 'Y', 'Z'] 0.1 s
```

Wynik ten sam, czas trzy razy krótszy. Przyspieszenie dotyczy tylko **czekania** (sieć, dysk, baza) —
obliczeń na procesorze `asyncio` nie przyspieszy, bo pętla zdarzeń ma jeden wątek.

## Gdy coś się nie uda

Domyślnie pierwszy wyjątek z którejkolwiek korutyny wylatuje z `await asyncio.gather(...)`.
Pozostałe korutyny **nie są przerywane** — działają dalej w tle:

```python
async def fail(name):
    await asyncio.sleep(0.01)
    raise ConnectionError(f"{name}: brak połączenia")

async def main():
    try:
        await asyncio.gather(fail("b"), fetch("c", 0.05))
    except ConnectionError as error:
        print("złapano:", error)
    await asyncio.sleep(0.1)

asyncio.run(main())
# start c
# złapano: b: brak połączenia
# koniec c            <- c dokończyło pracę mimo błędu b
```

Z argumentem `return_exceptions=True` wyjątki nie przerywają czekania, tylko trafiają **na listę wyników**
w miejsce wartości:

```python
async def main():
    results = await asyncio.gather(
        wait_and_upper("a", 0.01), fail("b"), return_exceptions=True
    )
    for result in results:
        print(type(result).__name__, result)
    errors = [r for r in results if isinstance(r, Exception)]
    print(len(errors))

asyncio.run(main())
# str A
# ConnectionError b: brak połączenia
# 1
```

Lista wyników ma tę samą kolejność co argumenty, więc łatwo sparować ją z danymi wejściowymi
(`zip` z modułu 02). Wyjątek rozpoznasz przez `isinstance(result, Exception)`.

## Partie — gdy nie wolno wszystkiego naraz

Czasem serwer pozwala tylko na kilka zapytań jednocześnie. Najprostsze rozwiązanie: dzielisz listę
na kawałki i każdy kawałek puszczasz osobno. Podział listy na partie to zwykłe wycinki:

```python
items = ["a", "b", "c", "d", "e"]
size = 2
for start in range(0, len(items), size):
    print(start, items[start:start + size])
# 0 ['a', 'b']
# 2 ['c', 'd']
# 4 ['e']
```

| `start` | wycinek | partia |
|---|---|---|
| 0 | `items[0:2]` | `['a', 'b']` |
| 2 | `items[2:4]` | `['c', 'd']` |
| 4 | `items[4:6]` | `['e']` — wycinek poza końcem listy po prostu jest krótszy |

## Typowe błędy

**Lista zamiast rozpakowania** — `gather` przyjmuje korutyny jako osobne argumenty:

```python
# ❌ TypeError
await asyncio.gather([fetch(name, 0.1) for name in names])
# ✅ gwiazdka
await asyncio.gather(*[fetch(name, 0.1) for name in names])
```

**`await` w pętli albo w wyrażeniu listowym** — to wciąż po kolei, tylko krócej zapisane:

```python
# ❌ 0.3 s
results = [await fetch(name, 0.1) for name in names]
# ✅ 0.1 s
results = await asyncio.gather(*(fetch(name, 0.1) for name in names))
```

**Zbieranie wyników w kolejności zakończenia** — dopisywanie do wspólnej listy wewnątrz korutyny
daje kolejność „kto pierwszy, ten lepszy”:

```python
done = []

async def fetch_and_store(name, seconds):
    # ❌ kolejność zależy od czasu odpowiedzi
    done.append(await fetch(name, seconds))

# ✅ ['A', 'B'] zawsze w tej kolejności
results = await asyncio.gather(fetch("a", 0.2), fetch("b", 0.1))
```

**`return_exceptions=True` i wyjątki traktowane jak wyniki** — na liście są obiekty wyjątków:

```python
# ❌ TypeError: object of type 'ConnectionError' has no len()
lengths = [len(r) for r in results]
# ✅ najpierw odfiltruj błędy
lengths = [len(r) for r in results if not isinstance(r, Exception)]
```

## Zadanie: sprawdzanie stron

Udawana funkcja `fetch(url)` to korutyna: czeka chwilę (każdy adres inaczej długo) i zwraca treść
strony — w testach to po prostu adres wielkimi literami (`"a.pl"` → `"A.PL"`). Niektóre adresy
zgłaszają `ConnectionError`. Testy sprawdzają nie tylko wyniki, ale też **kiedy** które pobranie
startuje — udawana sieć zapisuje każdy start i koniec.

1. **`async def fetch_all(urls, fetch)`** — pobiera wszystkie adresy **naraz** i zwraca listę wyników
   w kolejności `urls` — także wtedy, gdy późniejszy adres odpowie szybciej.
   `fetch_all(["a.pl", "b.pl"], fetch)` → `["A.PL", "B.PL"]`. Pusta lista → `[]`.
   `urls`, które nie jest listą (np. `None` albo napis), → `TypeError`. Jeśli któreś pobranie zgłosi
   wyjątek, ma on polecieć dalej.
2. **`async def fetch_report(urls, fetch)`** — też pobiera wszystko naraz, ale błąd jednego adresu
   nie przerywa pracy. Zwraca **krotkę** `(results, failed)`: `results` to słownik `{url: wynik}`
   udanych pobrań, a `failed` — lista adresów, których pobranie zgłosiło wyjątek, w kolejności `urls`.
   Np. dla `["a.pl", "b.pl", "c.pl"]`, gdy `b.pl` nie działa: `({"a.pl": "A.PL", "c.pl": "C.PL"}, ["b.pl"])`.
   Pusta lista → `({}, [])`. Adresy w `urls` się nie powtarzają. `urls`, które nie jest listą, → `TypeError`.
3. **`async def fetch_in_batches(urls, fetch, size)`** — serwer pozwala na najwyżej `size` pobrań
   naraz, więc pobieraj partiami: pierwsze `size` adresów naraz, a gdy **cała** partia się skończy —
   następne `size` adresów, i tak dalej (ostatnia partia może być mniejsza). Dla 5 adresów i `size=2`
   partie to `[a, b]`, `[c, d]`, `[e]`. Zwróć listę wszystkich wyników w kolejności `urls`; pusta lista → `[]`.
   - `size`, który nie jest typu `int` (np. `"2"`, `2.0`, `None`), → `TypeError`; `size < 1` → `ValueError`;
     `urls`, które nie jest listą, → `TypeError`.
   - Jeśli pobranie w którejś partii zgłosi wyjątek, ma on polecieć dalej, a kolejne partie
     nie mogą już wystartować.
