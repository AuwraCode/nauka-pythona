# Zadania w tle i anulowanie

`gather` uruchamia korutyny i od razu czeka na wszystkie. Czasem chcesz czegoś innego: puścić pracę
**w tle**, w międzyczasie zająć się czymś innym, a na wynik poczekać później — albo wcale, bo zadanie
okazało się niepotrzebne i trzeba je **anulować**. Do tego służą zadania (`asyncio.Task`).

## `create_task` — start teraz, wynik później

```python
import asyncio

async def brew_coffee():
    print("kawa: start")
    await asyncio.sleep(0.2)
    print("kawa: gotowa")
    return "kawa"

async def main():
    # kawa zaczyna się parzyć w tle
    task = asyncio.create_task(brew_coffee())
    print("robię tosty")
    await asyncio.sleep(0.1)
    print("tosty gotowe")
    # teraz czekamy na kawę
    coffee = await task
    print(f"śniadanie: tosty i {coffee}")

asyncio.run(main())   # całość trwa ok. 0.2 s, a nie 0.3 s
```

Na ekranie: `robię tosty`, `kawa: start`, `tosty gotowe`, `kawa: gotowa`, `śniadanie: tosty i kawa`.

| czas | `main` | zadanie `brew_coffee` |
|---|---|---|
| 0.0 s | `create_task` planuje zadanie; `robię tosty`; `await sleep(0.1)` oddaje sterowanie | czeka na swoją kolej |
| 0.0 s | śpi | rusza: `kawa: start`, zasypia na 0.2 s |
| 0.1 s | `tosty gotowe`; `await task` — czeka na kawę | śpi |
| 0.2 s | dostaje `'kawa'` → `śniadanie: tosty i kawa` | `kawa: gotowa`, zwraca `'kawa'` |

Zauważ, że `kawa: start` pojawia się **po** `robię tosty`: zadanie rusza dopiero wtedy, gdy `main`
odda sterowanie pętli zdarzeń, czyli przy najbliższym `await`.

Zadanie ma kilka przydatnych metod:

```python
async def main():
    # sleep może zwrócić wynik
    task = asyncio.create_task(asyncio.sleep(0.1, result="gotowe"))
    print(task.done())     # False — jeszcze trwa
    await asyncio.sleep(0.2)
    print(task.done())     # True
    print(task.result())   # gotowe
```

`task.result()` zwraca wynik zakończonego zadania — a jeśli zadanie zakończyło się wyjątkiem,
**zgłasza ten wyjątek**. `await task` działa tak samo, tylko najpierw czeka na koniec.

## Anulowanie krok po kroku

`task.cancel()` prosi zadanie o przerwanie pracy. W miejscu, w którym zadanie właśnie czeka (`await`),
wybucha wtedy `asyncio.CancelledError`. Zadanie może go złapać, posprzątać i **przekazać dalej**:

```python
async def worker(log):
    try:
        log.append("start")
        await asyncio.sleep(10)
        log.append("koniec")                 # nigdy się nie wykona
    except asyncio.CancelledError:
        log.append("anulowano — sprzątam")
        raise                                # przekaż anulowanie dalej!

async def main():
    log = []
    task = asyncio.create_task(worker(log))
    await asyncio.sleep(0.01)                # daj zadaniu wystartować
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        log.append("main: zadanie anulowane")
    print(log)
    # ['start', 'anulowano — sprzątam', 'main: zadanie anulowane']
    print(task.cancelled())  # True

asyncio.run(main())
```

| krok | `main` | `worker` |
|---|---|---|
| 1 | `create_task`, potem `sleep(0.01)` | `start`, zasypia na 10 s |
| 2 | `task.cancel()` — to tylko **prośba**, zadanie jeszcze śpi | — |
| 3 | `await task` — czeka, aż zadanie naprawdę się skończy | w miejscu `await sleep(10)` wybucha `CancelledError` → `except` → wpis do logu → `raise` |
| 4 | `await task` zgłasza `CancelledError` → `except` → wpis do logu | zakończone; `task.cancelled()` zwraca `True` |

Zamiast `except` możesz użyć `finally` — wykona się przy anulowaniu, przy błędzie i przy zwykłym końcu.

`CancelledError` dziedziczy po `BaseException`, a nie po `Exception`, więc `except Exception:`
go nie złapie — i dobrze: anulowanie nie jest zwykłym błędem i nie powinno przypadkiem utonąć
w obsłudze błędów.

## Kto pierwszy, ten lepszy: `asyncio.wait`

`asyncio.wait(tasks, return_when=...)` czeka na zbiór zadań i zwraca **dwa zbiory**: `done` (zakończone)
i `pending` (jeszcze trwające). Z `return_when=asyncio.FIRST_COMPLETED` wraca, gdy skończy się
pierwsze zadanie:

```python
async def main():
    slow = asyncio.create_task(asyncio.sleep(0.5, result="wolny"))
    fast = asyncio.create_task(asyncio.sleep(0.01, result="szybki"))
    done, pending = await asyncio.wait(
        {slow, fast}, return_when=asyncio.FIRST_COMPLETED
    )
    print(len(done), len(pending))   # 1 1
    print(done.pop().result())       # szybki
    for task in pending:
        task.cancel()                # wolnego już nie potrzebujemy

asyncio.run(main())                  # ok. 0.01 s
```

Inne wartości `return_when` to `asyncio.ALL_COMPLETED` (domyślna — czekaj na wszystkie)
i `asyncio.FIRST_EXCEPTION`. Zbiory nie mają kolejności, więc jeśli potrzebujesz wiedzieć,
*które* zadanie wygrało, zapamiętaj, co do czego należy.

W nowszym kodzie zobaczysz też `async with asyncio.TaskGroup() as group:` — grupa sama czeka na
utworzone w niej zadania, a gdy któreś się wysypie, anuluje resztę. W tej lekcji wystarczą
`create_task`, `cancel` i `wait`.

## Typowe błędy

**Połknięte `CancelledError`** — bez `raise` zadanie „kończy się normalnie”, a ten, kto je anulował,
dostaje `None` zamiast `CancelledError`:

```python
async def worker(log):
    try:
        await asyncio.sleep(10)
    except asyncio.CancelledError:
        # ❌ brak raise — task.cancelled() zwraca False
        log.append("sprzątam")

async def worker(log):
    try:
        await asyncio.sleep(10)
    except asyncio.CancelledError:
        log.append("sprzątam")
        # ✅ anulowanie idzie dalej
        raise
```

**Gołe `except:`** — łapie wszystko, także anulowanie:

```python
async def worker():
    try:
        await asyncio.sleep(10)
    # ❌ połyka CancelledError — zadania nie da się anulować
    except:
        return "błąd"

async def worker():
    try:
        await asyncio.sleep(10)
    # ✅ CancelledError tu nie wpadnie
    except Exception:
        return "błąd"
```

**Zadanie, na które nikt nie czeka** — gdy `main` się skończy, `asyncio.run` anuluje wszystko,
co zostało, więc praca przepada w połowie:

```python
async def main():
    # ❌ „raport wysłany” nigdy się nie wypisze
    asyncio.create_task(send_report())

async def main():
    task = asyncio.create_task(send_report())
    # coś innego w międzyczasie
    ...
    # ✅ trzymaj referencję i poczekaj
    await task
```

**Korutyny zamiast zadań w `asyncio.wait`** — od Pythona 3.11 to błąd:

```python
# ❌ TypeError: Passing coroutines is forbidden, use tasks explicitly.
await asyncio.wait([fetch("a"), fetch("b")])
# ✅
tasks = [asyncio.create_task(fetch("a")),
         asyncio.create_task(fetch("b"))]
await asyncio.wait(tasks)
```

**`cancel()` traktowane jak natychmiastowe** — tuż po `task.cancel()` zadanie wciąż trwa:

```python
task.cancel()
print(task.cancelled())    # ❌ False — anulowanie dopiero zaplanowane
try:
    await task             # ✅ poczekaj, aż zadanie obsłuży anulowanie
except asyncio.CancelledError:
    pass
print(task.cancelled())    # True
```

## Zadanie: pobieranie w tle

1. **`async def download(parts, fetch_part, saved)`** — pobiera części pliku **po kolei**: dla każdej
   nazwy z listy `parts` czeka na `await fetch_part(part)` i od razu dopisuje wynik do listy `saved`
   (część po części — tak testy widzą postęp). Zwraca liczbę pobranych części:
   `download(["a", "b"], fetch_part, saved)` → `2`, a `saved` to wtedy `["A", "B"]`. Pusta lista → `0`.
   - Gdy zadanie z `download` zostanie **anulowane** w trakcie, wyczyść `saved` (nie zostawiaj
     połowy pliku) i przepuść `CancelledError` dalej — po anulowaniu `task.cancelled()` ma zwrócić `True`.
   - `parts`, które nie jest listą (np. `None` albo napis), → `TypeError`.
2. **`async def with_heartbeat(work, beat, interval)`** — wykonuje długą pracę `await work()`, a w tym
   czasie w tle wysyła sygnały życia: zadanie utworzone przez `asyncio.create_task` woła `await beat()`
   od razu, a potem co `interval` sekund. Zwraca wynik `work()`. `work` i `beat` to bezargumentowe
   funkcje `async`.
   - Gdy praca się skończy — normalnie albo wyjątkiem — anuluj zadanie z sygnałami i poczekaj na jego
     koniec: po powrocie z `with_heartbeat` nie może przyjść już żaden sygnał.
   - Wyjątek z `work()` (np. `ValueError`) ma polecieć dalej.
   - `interval`, który nie jest liczbą (`int` ani `float`, np. `"0.1"` albo `None`), → `TypeError`;
     `interval <= 0` → `ValueError`. Sprawdź to, zanim cokolwiek uruchomisz.
3. **`async def first_response(urls, fetch)`** — ten sam plik leży na kilku serwerach lustrzanych;
   weź odpowiedź, która przyjdzie **pierwsza**. Uruchom `fetch(url)` dla każdego adresu jako osobne
   zadanie, poczekaj na pierwsze zakończone, **anuluj wszystkie pozostałe** i zwróć krotkę
   `(url, wynik)` zwycięzcy. Gdy najszybciej odpowiada `"de.mirror"`:
   `first_response(["pl.mirror", "de.mirror"], fetch)` → `("de.mirror", "plik z de.mirror")`.
   - Nie czekaj na wolniejsze serwery — po zwycięstwie mają zostać anulowane, a nie dokończone.
   - Jeśli pierwsze zakończone pobranie zgłosiło wyjątek (np. `ConnectionError`), też anuluj
     pozostałe i przepuść ten wyjątek dalej.
   - Pusta lista → `ValueError`; `urls`, które nie jest listą, → `TypeError`.
