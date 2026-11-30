# Kolejki: producent i konsument

`gather` sprawdza się, gdy od początku znasz całą listę pracy. Często jest inaczej: zadania
napływają po kawałku (zamówienia w restauracji, wiadomości, pliki do przetworzenia), a obsługuje je
kilku stałych pracowników. To wzorzec **producent–konsument**: producent wkłada zadania do kolejki,
konsumenci je wyjmują i wykonują. Kolejka oddziela jednych od drugich — żadna strona nie musi wiedzieć,
ile pracy jest ani jak szybko pracuje druga.

## `asyncio.Queue` w pigułce

```python
import asyncio

async def main():
    queue = asyncio.Queue()
    await queue.put("zupa")
    # bez czekania — kolejka bez limitu zawsze ma miejsce
    queue.put_nowait("pierogi")
    print(queue.qsize())           # 2
    # zupa — najstarszy element (FIFO: first in, first out)
    print(await queue.get())
    print(queue.get_nowait())      # pierogi
    print(queue.empty())           # True

asyncio.run(main())
```

Najważniejsza cecha: `await queue.get()` na **pustej** kolejce nie zgłasza błędu, tylko **czeka**,
aż ktoś coś włoży:

```python
async def late_producer(queue):
    await asyncio.sleep(0.1)
    await queue.put("kotlet")

async def main():
    queue = asyncio.Queue()
    producer = asyncio.create_task(late_producer(queue))
    print("czekam na danie...")
    dish = await queue.get()       # czeka ok. 0.1 s
    print("dostałem:", dish)       # dostałem: kotlet
    await producer

asyncio.run(main())
```

Kolejka z limitem, `asyncio.Queue(maxsize=2)`, przy `put()` czeka, aż zwolni się miejsce — dzięki temu
szybki producent nie zasypie wolnych konsumentów. `put_nowait()` na pełnej kolejce zgłasza
`asyncio.QueueFull`, a `get_nowait()` na pustej — `asyncio.QueueEmpty`.

## Producent, konsumenci i strażnik

Skąd konsument ma wiedzieć, że pracy już nie będzie? Najprostszy sposób to **strażnik** (*sentinel*):
umówiona wartość, np. `None`, która znaczy „koniec”. Producent wkłada go na sam koniec —
**po jednym dla każdego konsumenta**, bo każdy konsument zabiera z kolejki jeden.

```python
async def waiter(queue, dishes, cooks):
    for dish in dishes:
        await queue.put(dish)
    for _ in range(cooks):
        await queue.put(None)            # strażnik dla każdego kucharza

async def cook(name, queue, log):
    while True:
        dish = await queue.get()
        if dish is None:                 # strażnik — koniec pracy
            log.append(f"{name}: koniec")
            return
        log.append(f"{name}: {dish}")
        await asyncio.sleep(0.1)         # gotowanie

async def main():
    queue = asyncio.Queue()
    log = []
    await asyncio.gather(
        waiter(queue, ["zupa", "pierogi", "sałatka"], 2),
        cook("Ala", queue, log),
        cook("Olek", queue, log),
    )
    return log

asyncio.run(main())
# ['Ala: zupa', 'Olek: pierogi', 'Ala: sałatka',
#  'Olek: koniec', 'Ala: koniec']
```

Krok po kroku (kolejka zapisana od przodu, czyli od elementu, który wyjdzie pierwszy):

| czas | kolejka | Ala | Olek |
|---|---|---|---|
| 0.0 s | `zupa, pierogi, sałatka, None, None` | — | — |
| 0.0 s | `sałatka, None, None` | bierze `zupa`, gotuje | bierze `pierogi`, gotuje |
| 0.1 s | `None` | bierze `sałatka`, gotuje | bierze `None` → koniec |
| 0.2 s | pusta | bierze `None` → koniec | — |

Gdyby strażnik był tylko jeden, Olek zabrałby go o 0.1 s, a Ala o 0.2 s czekałaby na `get()`
w nieskończoność — `gather` nigdy by się nie skończył i program by się zawiesił.

## `task_done()` i `join()`

Kolejka liczy **niedokończone** elementy: każde `put()` dodaje 1, każde `task_done()` odejmuje 1.
`await queue.join()` czeka, aż licznik spadnie do zera. To drugi sposób kończenia pracy — bez strażników:

```python
async def cook_forever(queue, log):
    while True:
        dish = await queue.get()
        log.append(dish)
        await asyncio.sleep(0.01)
        queue.task_done()                    # „to danie jest gotowe”

async def main():
    queue = asyncio.Queue()
    log = []
    cooks = [
        asyncio.create_task(cook_forever(queue, log)) for _ in range(2)
    ]
    for dish in ["zupa", "pierogi", "sałatka"]:
        queue.put_nowait(dish)
    await queue.join()                       # wszystkie dania gotowe
    for task in cooks:
        # kucharze czekają na get() bez końca — kończymy ich
        task.cancel()
    return log

asyncio.run(main())   # ['zupa', 'pierogi', 'sałatka']
```

| zdarzenie | niedokończone |
|---|---|
| 3 × `put_nowait` | 3 |
| `task_done()` po zupie | 2 |
| `task_done()` po pierogach | 1 |
| `task_done()` po sałatce | 0 → `join()` wraca |

`task_done()` wywołuje się raz na każde `get()` — także wtedy, gdy wyjęty element był strażnikiem.
Od Pythona 3.13 kolejkę da się też zamknąć przez `queue.shutdown()`; my zostaniemy przy strażnikach.

## Typowe błędy

**Jeden strażnik dla wielu konsumentów** — pozostali czekają w nieskończoność:

```python
# ❌ dwóch kucharzy, jeden strażnik — drugi nigdy nie skończy
await queue.put(None)

for _ in range(cooks):
    # ✅ strażnik dla każdego
    await queue.put(None)
```

**`queue.empty()` zamiast czekania** — konsument kończy pracę, zanim producent zdąży cokolwiek włożyć:

```python
# ❌ pusta kolejka na starcie = koniec pracy
while not queue.empty():
    dish = await queue.get()

# ✅ czekaj na get(), kończ dopiero na strażniku
while True:
    dish = await queue.get()
    if dish is None:
        break
```

**Brak `task_done()`** — `join()` nigdy nie wróci:

```python
dish = await queue.get()
log.append(dish)                  # ❌ licznik niedokończonych nie maleje

dish = await queue.get()
log.append(dish)
queue.task_done()                 # ✅ po każdym get()
```

**Konsument przed producentem, jeden po drugim** — konsument czeka na dania, których nikt nie włoży:

```python
# ❌ program stoi w tym miejscu
await cook("Ala", queue, log)
await waiter(queue, dishes, 1)

# ✅ obaj naraz
await asyncio.gather(waiter(queue, dishes, 1), cook("Ala", queue, log))
```

**Strażnik rozpakowany jak zwykły element** — najpierw sprawdź, czy to nie on:

```python
# ❌ dla None: TypeError: cannot unpack non-iterable NoneType object
name, quantity = await queue.get()

order = await queue.get()
# ✅
if order is None:
    return
name, quantity = order
```

## Zadanie: kuchnia

Kelner (producent) wkłada zamówienia do kolejki, a kilku kucharzy (konsumentów) wyjmuje je i gotuje.
Udawany kucharz `handle(dish)` to korutyna: gotuje chwilę (każde danie inaczej długo) i zwraca
`"gotowe: <danie>"`. Umowa kolejki: każde zamówienie to para `(index, dish)` — `index` to pozycja dania
na liście zamówień (od 0) — a `None` to strażnik „koniec pracy”.

1. **`async def produce(queue, items, workers)`** — wkłada do `queue` pary `(index, item)` dla wszystkich
   elementów `items` w ich kolejności, a na końcu `workers` strażników `None` (po jednym na konsumenta).
   Zwraca liczbę włożonych elementów, bez strażników.
   `produce(queue, ["zupa", "pierogi"], 2)` → `2`, a w kolejce leżą: `(0, "zupa")`, `(1, "pierogi")`, `None`, `None`.
   - `items`, które nie jest listą (np. `None` albo napis), → `TypeError`; `workers`, które nie jest typu `int`
     (np. `"2"`, `2.0`, `None`), → `TypeError`; `workers < 1` → `ValueError`.
     Sprawdź to, **zanim** cokolwiek włożysz do kolejki.
2. **`async def consume(queue, handle, results)`** — pracuje w pętli: czeka na element (`await queue.get()`),
   a dla pary `(index, item)` zapisuje `results[index] = await handle(item)`. Lista `results` jest już
   przygotowana — ma odpowiednią długość.
   - Na strażniku `None` kończy pracę i zwraca, ile elementów przetworzył. Elementów leżących
     w kolejce za strażnikiem nie rusza — są dla innych konsumentów.
   - Gdy kolejka jest pusta, **czeka** na kolejne elementy — bez strażnika nie kończy pracy.
   - Po każdym `get()` — także po wyjęciu strażnika — wywołuje `queue.task_done()`, żeby `queue.join()`
     wiedziało, że wszystko obsłużone.
3. **`async def process_all(items, handle, workers)`** — składa wszystko w całość: tworzy kolejkę,
   przygotowuje `results = [None] * len(items)`, uruchamia **naraz** jednego producenta (`produce`)
   i `workers` konsumentów (`consume`), czeka, aż wszyscy skończą, i zwraca `results` — wyniki
   w kolejności `items`, choć dania kończą się w różnej kolejności. Każde danie gotuje się dokładnie raz,
   a naraz gotuje się tyle dań, ilu jest kucharzy (albo mniej, gdy dań jest mniej).
   Pusta lista → `[]`. Złe `items` albo `workers` → te same wyjątki co w `produce`.
