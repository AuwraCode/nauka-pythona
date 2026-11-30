# Korutyny: async i await

Programy, które piszesz w pracy, dużo **czekają**: na odpowiedź serwera, na bazę danych, na plik
z dysku. Zwykły kod czeka bezczynnie — przez sekundę oczekiwania na sieć nie robi nic innego.
Programowanie asynchroniczne pozwala w tym czasie zająć się czymś innym, np. wysłać kolejne zapytanie.

Analogia: kelner przyjmuje zamówienie, zanosi je do kuchni i **nie stoi przy okienku**, tylko
w tym czasie obsługuje następny stolik. Wraca, gdy danie jest gotowe. W Pythonie takim kelnerem
jest **pętla zdarzeń** (*event loop*) z modułu `asyncio`.

## `async def` — funkcja, która tworzy korutynę

```python
import asyncio

async def greet(name):
    print(f"Cześć, {name}!")
    return len(name)

coro = greet("Ala")         # nic się nie wypisało!
print(type(coro))           # <class 'coroutine'>
result = asyncio.run(coro)  # dopiero teraz: Cześć, Ala!
print(result)               # 3
```

Wywołanie funkcji `async def` **nie wykonuje jej ciała** — zwraca obiekt *korutyny* (coroutine),
czyli zadanie „zamrożone” do wykonania. Ciało ruszy dopiero wtedy, gdy ktoś na korutynę poczeka
(`await`) albo uruchomi ją przez `asyncio.run()`.

## `await` — poczekaj na wynik

Wewnątrz `async def` słowo `await` uruchamia inną korutynę i czeka na jej wynik:

```python
async def get_price(product):
    # udajemy zapytanie do sklepu: 0.1 s czekania
    await asyncio.sleep(0.1)
    return 2.5

async def basket_total():
    bread = await get_price("chleb")
    milk = await get_price("mleko")
    return bread + milk

asyncio.run(basket_total())    # 5.0 — po ok. 0.2 s
```

`asyncio.sleep(0.1)` to asynchroniczna wersja `time.sleep`: korutyna zasypia, ale **oddaje sterowanie**
pętli zdarzeń, która w tym czasie może wykonywać inne korutyny. W tym module `asyncio.sleep` udaje
czekanie na sieć — prawdziwych zapytań nie wysyłamy.

`await` wolno napisać tylko wewnątrz `async def`. W zwykłej funkcji Python zgłosi `SyntaxError`.

### Trzy wyrażenia, które łatwo pomylić

| wyrażenie | co to jest |
|---|---|
| `get_price` | funkcja — przepis na korutynę |
| `get_price("chleb")` | obiekt korutyny — nic się jeszcze nie wykonało |
| `await get_price("chleb")` | wynik, np. `2.5` |

Funkcje `async` przekazuje się jako argumenty tak samo jak zwykłe (moduł 03). W zadaniu dostaniesz
z zewnątrz funkcję `get_rate` — testy podstawiają pod nią udawane API kantoru, a Ty tylko na nią czekasz.

## Krok po kroku: kolejne `await` się sumują

```python
async def fetch(name, seconds):
    print(f"start {name}")
    await asyncio.sleep(seconds)
    print(f"koniec {name}")
    return name.upper()

async def main():
    a = await fetch("a", 0.2)
    b = await fetch("b", 0.1)
    return [a, b]

print(asyncio.run(main()))
# start a, koniec a, start b, koniec b, ['A', 'B']
```

| czas | co się dzieje |
|---|---|
| 0.0 s | `main` czeka na `fetch("a", 0.2)` → wypisuje `start a`, korutyna `a` zasypia |
| 0.2 s | `a` się budzi → `koniec a`; `main` dostaje `'A'` i dopiero teraz woła `fetch("b", 0.1)` → `start b` |
| 0.3 s | `koniec b`; `main` zwraca `['A', 'B']` |

`await` znaczy „poczekaj, aż to się skończy” — dwa `await` jedno po drugim trwają tyle, ile oba
razem (0.3 s). Jak uruchomić je naraz, zobaczysz w następnej lekcji.

## `asyncio.run()` — most między zwykłym a asynchronicznym kodem

`asyncio.run(korutyna)`:

1. tworzy pętlę zdarzeń,
2. uruchamia korutynę i czeka, aż się skończy,
3. zamyka pętlę i **zwraca wynik** korutyny (albo przepuszcza jej wyjątek).

Wywołujesz ją w zwykłym, synchronicznym kodzie — zwykle raz, na samej górze programu. Testy w tym
module robią właśnie to: `asyncio.run(convert(100, "EUR", get_rate))`. Wewnątrz korutyny
`asyncio.run` nie zadziała (`RuntimeError: asyncio.run() cannot be called from a running event loop`) —
tam używasz `await`.

## Wyjątki przechodzą przez `await`

Wyjątek zgłoszony w korutynie „wypływa” z `await` tak samo jak ze zwykłego wywołania funkcji,
więc łapiesz go zwykłym `try` / `except` (moduł 03):

```python
async def risky():
    await asyncio.sleep(0.01)
    raise ValueError("serwer odpowiedział bzdurami")

async def main():
    try:
        await risky()
    except ValueError as error:
        return f"złapano: {error}"

asyncio.run(main())   # 'złapano: serwer odpowiedział bzdurami'
```

Jeśli wyjątku nie złapiesz, przejdzie przez wszystkie `await` aż do `asyncio.run()`, a ta zgłosi go dalej.

## Typowe błędy

**Brak `await`** — zamiast wyniku dostajesz obiekt korutyny:

```python
async def double_price(get_price, product):
    # ❌ price to korutyna, nie liczba
    price = get_price(product)
    # TypeError: unsupported operand type(s) for *:
    # 'coroutine' and 'int'
    return price * 2

async def double_price(get_price, product):
    # ✅ price to liczba
    price = await get_price(product)
    return price * 2
```

Python dorzuca wtedy ostrzeżenie `RuntimeWarning: coroutine 'get_price' was never awaited` — to znak,
że gdzieś brakuje `await`.

**`time.sleep` w korutynie** — usypia całą pętlę zdarzeń, więc w tym czasie nic innego nie działa:

```python
async def wait_for_server():
    time.sleep(1)            # ❌ cały program stoi
    await asyncio.sleep(1)   # ✅ czeka tylko ta korutyna
```

**`await` w zwykłej funkcji** — `SyntaxError: 'await' outside async function`:

```python
def total(get_price):
    return await get_price("chleb")    # ❌ def bez async

async def total(get_price):
    return await get_price("chleb")    # ✅
```

**Korutyna wywołana ze zwykłego kodu bez `asyncio.run`** — dostajesz obiekt korutyny, a jej ciało
nigdy się nie wykona:

```python
# ❌ <coroutine object basket_total at 0x...>
result = basket_total()
# ✅ 5.0
result = asyncio.run(basket_total())
```

## Zadanie: kantor

Kantor podaje kursy walut przez (udawane) API. Funkcja `get_rate(currency)` jest korutyną:
`await get_rate("EUR")` zwraca kurs euro w złotówkach, np. `4.25`. Dla waluty, której kantor nie zna,
`get_rate` zgłasza `KeyError`. Testy przekazują `get_rate` jako argument.

1. **`async def convert(amount, currency, get_rate)`** — przelicza `amount` w walucie `currency`
   na złotówki: `amount * kurs`, zaokrąglone do 2 miejsc funkcją `round()`.
   Przykład: `convert(100, "EUR", get_rate)` → `425.0` (przy kursie 4.25).
   - O kurs pytaj dokładnie raz. Dla `"PLN"` nie pytaj wcale (nie wywołuj `get_rate`) — złotówki
     zostają złotówkami: `convert(50, "PLN", get_rate)` → `50`.
   - `amount`, który nie jest liczbą (`int` ani `float`, np. `"100"` albo `None`) → `TypeError`;
     ujemny `amount` → `ValueError`. Sprawdź to, **zanim** zapytasz o kurs.
   - `KeyError` z `get_rate` (nieznana waluta) nie łap — niech poleci dalej.
2. **`async def wallet_value(wallet, get_rate)`** — wartość całego portfela w złotówkach.
   `wallet` to słownik `{waluta: kwota}`, np. `{"EUR": 100, "USD": 10}` → `464.0` (przy kursach EUR 4.25
   i USD 3.90: 425 + 39).
   Przelicz każdą pozycję przez `convert` — po kolei, w kolejności słownika — zsumuj i zaokrąglij
   sumę do 2 miejsc. Pusty portfel → `0.0`. `wallet`, który nie jest słownikiem (np. `None`,
   lista albo napis) → `TypeError`. Błędy z `convert` (zła kwota, nieznana waluta) mają polecieć dalej.
3. **`def wallet_value_sync(wallet, get_rate)`** — **zwykła** funkcja (bez `async`), która uruchamia
   `wallet_value` przez `asyncio.run()` i zwraca gotowy wynik — liczbę, a nie korutynę.
   Testy wywołują ją bez `asyncio.run`: `wallet_value_sync({"EUR": 100, "USD": 10}, get_rate)` → `464.0`.
