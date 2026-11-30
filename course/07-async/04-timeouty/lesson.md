# Limity czasu: timeout i wait_for

Serwer, który nie odpowiada, potrafi zawiesić program na zawsze — `await` czeka cierpliwie, ile trzeba.
W prawdziwych systemach każda operacja sieciowa ma **limit czasu**: po jego przekroczeniu przerywasz
czekanie, zwracasz wartość zastępczą albo próbujesz jeszcze raz. `asyncio` daje do tego dwa narzędzia:
`asyncio.wait_for()` i `asyncio.timeout()`.

## `wait_for` — limit dla jednego `await`

```python
import asyncio

async def slow():
    await asyncio.sleep(1)
    return "wynik"

async def main():
    try:
        return await asyncio.wait_for(slow(), timeout=0.1)
    except TimeoutError:
        return "za długo!"

asyncio.run(main())   # 'za długo!' — po ok. 0.1 s, a nie po sekundzie
```

`asyncio.wait_for(korutyna, timeout)` zwraca wynik korutyny, jeśli zdąży w ciągu `timeout` sekund.
Jeśli nie zdąży — **anuluje ją** i zgłasza `TimeoutError` (to wbudowany wyjątek; `asyncio.TimeoutError`
to od Pythona 3.11 ta sama klasa). `timeout=None` znaczy „bez limitu”.

## Co się dzieje z przerwaną korutyną — krok po kroku

Przerwana korutyna dostaje `CancelledError` — dokładnie jak przy `task.cancel()` z poprzedniej lekcji —
więc może posprzątać:

```python
async def slow_with_log(log):
    try:
        await asyncio.sleep(1)
    except asyncio.CancelledError:
        log.append("slow: przerwano mnie")
        raise

async def main():
    log = []
    try:
        await asyncio.wait_for(slow_with_log(log), timeout=0.05)
    except TimeoutError:
        log.append("main: TimeoutError")
    return log

asyncio.run(main())   # ['slow: przerwano mnie', 'main: TimeoutError']
```

| czas | co się dzieje |
|---|---|
| 0.00 s | `wait_for` uruchamia `slow_with_log` i nastawia „budzik” na 0.05 s |
| 0.05 s | budzik dzwoni: `wait_for` anuluje korutynę → w jej `await asyncio.sleep(1)` wybucha `CancelledError` → wpis do logu, `raise` |
| 0.05 s | `wait_for` czeka, aż korutyna skończy sprzątanie, i zamienia anulowanie na `TimeoutError` → `except` w `main` |

Kolejność wpisów w logu pokazuje, że sprzątanie odbywa się **przed** zgłoszeniem `TimeoutError`.

## `asyncio.timeout` — limit dla całego bloku

Gdy limit ma objąć kilka operacji naraz, użyj bloku `async with`:

```python
async def step(name, seconds, log):
    await asyncio.sleep(seconds)
    log.append(name)

async def main():
    log = []
    try:
        async with asyncio.timeout(0.1):
            await step("ciasto", 0.04, log)
            await step("nadzienie", 0.04, log)
            await step("pieczenie", 0.04, log)
    except TimeoutError:
        log.append("koniec czasu!")
    return log

asyncio.run(main())   # ['ciasto', 'nadzienie', 'koniec czasu!']
```

| czas | zdarzenie |
|---|---|
| 0.00 s | wejście do bloku — limit upływa o 0.10 s |
| 0.04 s | `ciasto` gotowe |
| 0.08 s | `nadzienie` gotowe, start pieczenia (skończyłoby się o 0.12 s) |
| 0.10 s | limit minął: trwające `await` dostaje `CancelledError`, a przy wyjściu z bloku pojawia się `TimeoutError` |

Każdy krok z osobna mieści się w 0.1 s, ale razem już nie — limit jest wspólny dla wszystkiego
w bloku. To, co zdążyło się wykonać przed przerwaniem (tu: wpisy w `log`), zostaje.

## `wait_for` czy `timeout`?

| | `await asyncio.wait_for(aw, t)` | `async with asyncio.timeout(t):` |
|---|---|---|
| co ogranicza | jedno wyrażenie | cały blok — dowolnie wiele `await` |
| wynik | zwraca wynik `aw` | brak — przypisuj wyniki w środku bloku |
| gdzie łapać `TimeoutError` | wokół `await wait_for(...)` | wokół całego `async with` |

## Typowe błędy

**`except TimeoutError` wewnątrz bloku `timeout`** — w środku przerwane `await` dostaje `CancelledError`;
`TimeoutError` pojawia się dopiero przy wyjściu z bloku:

```python
async with asyncio.timeout(0.05):
    try:
        await asyncio.sleep(1)
    except TimeoutError:              # ❌ tu nigdy nie trafisz
        print("za długo")

try:
    async with asyncio.timeout(0.05):
        await asyncio.sleep(1)
except TimeoutError:                  # ✅ na zewnątrz bloku
    print("za długo")
```

**Ta sama korutyna w kolejnej próbie** — korutynę da się uruchomić tylko raz:

```python
coro = slow()
for attempt in range(2):
    try:
        # ❌ druga próba:
        # RuntimeError: cannot reuse already awaited coroutine
        await asyncio.wait_for(coro, 0.01)
    except TimeoutError:
        pass

for attempt in range(2):
    try:
        # ✅ nowa korutyna w każdej próbie
        await asyncio.wait_for(slow(), 0.01)
    except TimeoutError:
        pass
```

**Za szerokie `except`** — `except Exception` zamieni na wartość zastępczą każdy błąd, także taki,
który powinien polecieć dalej:

```python
async def load():
    try:
        return await asyncio.wait_for(broken(), 1)
    # ❌ ConnectionError też znika — 'brak danych' ukrywa awarię
    except Exception:
        return "brak danych"

async def load():
    try:
        return await asyncio.wait_for(broken(), 1)
    # ✅ tylko przekroczenie czasu; ConnectionError leci dalej
    except TimeoutError:
        return "brak danych"
```

**`time.sleep` w korutynie** — limit czasu nie zadziała, bo zablokowana pętla zdarzeń nie ma kiedy
go zgłosić:

```python
async with asyncio.timeout(0.05):
    # ❌ blok kończy się normalnie po 0.2 s — bez TimeoutError
    time.sleep(0.2)
async with asyncio.timeout(0.05):
    # ✅ TimeoutError po 0.05 s
    await asyncio.sleep(0.2)
```

## Zadanie: niecierpliwy klient

Udawana korutyna `fetch(url)` odpowiada po różnym czasie (w testach: 1 ms albo pół sekundy)
i zwraca napis `"odpowiedź <url>"`. Twoje korutyny mają nie czekać dłużej, niż pozwala limit,
a przerwane pobranie musi zostać **anulowane** — `wait_for` i `timeout` robią to same.

Limity czasu (`timeout`, `deadline`) to liczby sekund: wartość, która nie jest liczbą (`int` ani `float`,
np. `None` albo `"1"`), → `TypeError`; liczba `<= 0` → `ValueError`. Sprawdź je, zanim cokolwiek pobierzesz.

1. **`async def fetch_or_default(url, fetch, timeout, default=None)`** — zwraca `await fetch(url)`,
   jeśli odpowiedź przyjdzie w ciągu `timeout` sekund, a w przeciwnym razie `default`.
   `fetch_or_default("a.pl", fetch, 0.1)` → `"odpowiedź a.pl"`, a przy wolnym serwerze → `None`.
   Inne wyjątki z `fetch` (np. `ConnectionError`) mają polecieć dalej — nie zamieniaj ich na `default`.
2. **`async def fetch_with_retries(url, fetch, timeout, attempts)`** — próbuje najwyżej `attempts` razy,
   a każda próba ma **własny** limit `timeout`. Zwraca pierwszą odpowiedź, która zdąży; po sukcesie
   nie próbuje dalej. Jeśli żadna próba nie zdąży, zgłoś `TimeoutError`. Inne wyjątki z `fetch` mają
   polecieć od razu, bez ponawiania. `attempts`, które nie jest typu `int` (np. `"3"`, `2.5`, `None`),
   → `TypeError`; `attempts < 1` → `ValueError`.
3. **`async def fetch_until_deadline(urls, fetch, deadline)`** — pobiera adresy **po kolei**, ale na
   wszystkie razem ma tylko `deadline` sekund (jeden wspólny limit, a nie osobny dla każdego adresu).
   Zwraca krotkę `(results, skipped)`: słownik `{url: odpowiedź}` adresów pobranych przed upływem czasu
   i listę pozostałych adresów — przerwanego i tych, do których nie doszło — w kolejności `urls`.
   Gdy z `["a.pl", "b.pl", "c.pl", "d.pl"]` trzeci serwer jest wolny:
   `({"a.pl": "odpowiedź a.pl", "b.pl": "odpowiedź b.pl"}, ["c.pl", "d.pl"])`.
   Po upływie limitu nie zaczynaj kolejnych pobrań. Pusta lista → `({}, [])`; `urls`, które nie jest
   listą (np. `None` albo napis), → `TypeError`. Adresy w `urls` się nie powtarzają.
