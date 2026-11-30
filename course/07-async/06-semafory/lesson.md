# Semafory: limit współbieżności

`gather` na tysiącu adresów otworzy tysiąc połączeń naraz. Serwer odpowie wtedy błędem „za dużo
zapytań” (HTTP 429), baza danych odmówi kolejnych połączeń, a system skończy się na limicie otwartych
plików. Potrzebujesz zasady „**najwyżej N naraz**” — i właśnie to robi semafor.

## `asyncio.Semaphore` — bramka z licznikiem miejsc

Semafor ma licznik wolnych miejsc. `async with semaphore:` zajmuje miejsce (a gdy wolnych nie ma —
**czeka**, aż ktoś zwolni), a wyjście z bloku je oddaje — także wtedy, gdy w środku poleci wyjątek.

```python
import asyncio

async def job(name, semaphore, log):
    # zajmij miejsce albo poczekaj na wolne
    async with semaphore:
        log.append(f"start {name}")
        await asyncio.sleep(0.1)
        log.append(f"koniec {name}")
    # koniec bloku = miejsce wraca do semafora

async def main():
    semaphore = asyncio.Semaphore(2)      # najwyżej 2 naraz
    log = []
    await asyncio.gather(
        *(job(name, semaphore, log) for name in "ABCD")
    )
    return log

asyncio.run(main())   # po ok. 0.2 s:
# ['start A', 'start B', 'koniec A', 'koniec B',
#  'start C', 'start D', 'koniec C', 'koniec D']
```

`gather` startuje wszystkie cztery korutyny, ale przez bramkę przechodzą tylko dwie naraz:

| czas | zdarzenie | wolne miejsca |
|---|---|---|
| 0.0 s | A wchodzi | 1 |
| 0.0 s | B wchodzi | 0 |
| 0.0 s | C i D czekają przy `async with` | 0 |
| 0.1 s | A i B kończą i zwalniają miejsca | 2 |
| 0.1 s | C i D wchodzą | 0 |
| 0.2 s | C i D kończą | 2 |

Bez semafora całość trwałaby 0.1 s (wszystkie naraz), a po kolei — 0.4 s.

## Semafor a partie z lekcji 02

W partiach każda grupa czeka na swojego **najwolniejszego** członka. Semafor wpuszcza następne zadanie,
gdy tylko zwolni się **jakiekolwiek** miejsce:

```python
import time

async def work(seconds):
    await asyncio.sleep(seconds)

async def in_batches(durations, size):
    for start in range(0, len(durations), size):
        await asyncio.gather(
            *(work(d) for d in durations[start:start + size])
        )

async def with_semaphore(durations, limit):
    semaphore = asyncio.Semaphore(limit)

    async def limited(seconds):
        async with semaphore:
            await work(seconds)

    await asyncio.gather(*(limited(d) for d in durations))

durations = [0.3, 0.1, 0.1, 0.1]
for function in (in_batches, with_semaphore):
    start = time.perf_counter()
    asyncio.run(function(durations, 2))
    print(function.__name__, f"{time.perf_counter() - start:.1f} s")

# in_batches 0.4 s
# with_semaphore 0.3 s
```

| czas | partie po 2 | semafor z 2 miejscami |
|---|---|---|
| 0.0 s | start A (0.3 s) i B (0.1 s) | start A (0.3 s) i B (0.1 s) |
| 0.1 s | B gotowe — jego miejsce stoi puste, bo partia czeka na A | B gotowe → startuje C |
| 0.2 s | | C gotowe → startuje D |
| 0.3 s | A gotowe → startują C i D | A i D gotowe — koniec |
| 0.4 s | C i D gotowe — koniec | |

## Jak sprawdzić, ile działa naraz

Testy w tej lekcji liczą równoczesne wywołania prostym licznikiem:

```python
class Tracker:
    def __init__(self):
        self.running = 0
        self.peak = 0                     # największa liczba naraz

    async def work(self, seconds):
        self.running += 1
        self.peak = max(self.peak, self.running)
        await asyncio.sleep(seconds)
        self.running -= 1
```

Z semaforem na 2 miejsca i pięcioma zadaniami `peak` wynosi 2, a bez semafora — 5. Licznik nie
potrzebuje żadnej ochrony: pętla zdarzeń przełącza korutyny tylko przy `await`, więc kod między
dwoma `await` wykonuje się w całości, bez wtrąceń.

## Kilka semaforów naraz

Limitów bywa więcej niż jeden — np. „najwyżej 2 zapytania naraz do jednego serwera i najwyżej 10
w ogóle”. Wtedy każdy zasób ma własny semafor: ogólny jest jeden, a „serwerowe” trzymasz w słowniku
`{serwer: semafor}`. Zadanie przechodzi przez kilka bramek po kolei (zagnieżdżone `async with`) —
i kolejność ma znaczenie: zadanie, które czeka przy drugiej bramce, wciąż zajmuje miejsce w pierwszej.

`asyncio.Lock()` to semafor z jednym miejscem — chroni fragment kodu, który w danej chwili może
wykonywać tylko jedna korutyna.

## Typowe błędy

**Semafor tworzony w każdym wywołaniu** — każda korutyna ma własną bramkę, więc limitu nie ma:

```python
async def limited(seconds):
    # ❌ nowy semafor za każdym razem — peak wynosi 5
    async with asyncio.Semaphore(2):
        await tracker.work(seconds)

# ✅ jeden semafor, wspólny dla wszystkich korutyn
semaphore = asyncio.Semaphore(2)

async def limited(seconds):
    async with semaphore:
        await tracker.work(seconds)
```

**Ręczne `acquire()` bez `finally`** — wyjątek przeskakuje `release()` i miejsce przepada na zawsze;
po kilku błędach nikt już nie wejdzie:

```python
await semaphore.acquire()
await risky()            # ❌ ValueError tutaj = release() się nie wykona
semaphore.release()

async with semaphore:    # ✅ miejsce wraca także po wyjątku
    await risky()
```

**Semafor na poziomie modułu** — przywiązuje się do pętli zdarzeń, w której pierwszy raz musiał
kogoś zatrzymać. Każde `asyncio.run()` (np. w każdym teście) tworzy nową pętlę:

```python
# ❌ w drugim asyncio.run:
# RuntimeError: ... is bound to a different event loop
semaphore = asyncio.Semaphore(2)

async def fetch_many(urls):
    # ✅ nowy semafor przy każdym wywołaniu
    semaphore = asyncio.Semaphore(2)
    ...
```

**Limit 0** — `asyncio.Semaphore(0)` jest poprawny, ale nikogo nie wpuści i program stanie;
`asyncio.Semaphore(-1)` od razu zgłasza `ValueError`. Dlatego limit sprawdza się przed utworzeniem semafora:

```python
# ❌ dla limit=0 wszystko czeka w nieskończoność
semaphore = asyncio.Semaphore(limit)

# ✅
if limit < 1:
    raise ValueError("limit musi być co najmniej 1")
semaphore = asyncio.Semaphore(limit)
```

## Zadanie: miniatury z limitem

Aplikacja pobiera miniatury zdjęć z kilku serwerów. Udawana korutyna `fetch(url)` czeka chwilę
i zwraca `"miniatura <url>"`; niektóre adresy zgłaszają `ConnectionError`. Testy liczą, ile pobrań
trwa naraz — łącznie i na każdym serwerze — oraz kiedy które startuje.

Wspólne zasady obu korutyn:

- Wyniki w kolejności `urls`; pusta lista → `[]`.
- Pobranie, które zgłosi wyjątek (dowolny `Exception`), daje w wyniku `None` — reszta pracuje dalej,
  a zajęte przez nie miejsce musi się zwolnić.
- `urls`, które nie jest listą, → `TypeError`. Limity (`limit`, `per_host`, `total`) muszą być typu `int`
  (np. `"2"`, `2.0` albo `None` → `TypeError`) i wynosić co najmniej 1 (inaczej `ValueError`).

1. **`async def fetch_limited(urls, fetch, limit)`** — pobiera wszystkie adresy, ale naraz trwa najwyżej
   `limit` pobrań. Gdy któreś się skończy, następne rusza **od razu** — bez czekania na pozostałe
   (to nie są partie z lekcji 02). Przy 6 adresach i `limit=2` naraz trwają dokładnie 2 pobrania,
   a przy `limit=10` — wszystkie 6.
   `fetch_limited(["a.pl/1", "a.pl/2", "a.pl/3"], fetch, 2)` →
   `["miniatura a.pl/1", "miniatura a.pl/2", "miniatura a.pl/3"]`.
2. **`async def fetch_per_host(urls, fetch, per_host, total)`** — dwa limity naraz: z jednego serwera
   najwyżej `per_host` pobrań jednocześnie i najwyżej `total` pobrań jednocześnie w ogóle. Serwer (host)
   to część adresu przed pierwszym `/`: `"a.pl/2"` → `"a.pl"`. Różne serwery nie blokują się nawzajem
   (poza wspólnym limitem `total`). Dla adresów `a.pl/1`–`a.pl/4`, `b.pl/1`, `b.pl/2`, `c.pl/1`
   z `per_host=2` i dużym `total` naraz trwa 5 pobrań: 2 z `a.pl`, 2 z `b.pl` i 1 z `c.pl`.
   **Najpierw zajmij miejsce na serwerze, a dopiero potem miejsce ogólne.** W odwrotnej kolejności
   zadanie czekające na zajęty serwer trzymałoby miejsce ogólne, z którego mógłby skorzystać inny
   serwer — test to sprawdza.
