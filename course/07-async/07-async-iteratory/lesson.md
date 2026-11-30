# Asynchroniczne generatory i async for

W module 06 generatory (`yield`) oddawały dane po kawałku, zamiast budować od razu całą listę.
Co jednak, gdy zdobycie **każdego** kawałka wymaga czekania — kolejna strona wyników z API, kolejna
porcja wiadomości z serwera? Zwykły generator nie może użyć `await`. Może za to **asynchroniczny generator**.

## `async def` + `yield` = asynchroniczny generator

```python
import asyncio

# zwykły generator — przypomnienie z modułu 06
def countdown_sync(n):
    while n > 0:
        yield n
        n -= 1

# asynchroniczny generator: wolno w nim czekać
async def countdown(n):
    while n > 0:
        # np. czekanie na kolejną porcję danych
        await asyncio.sleep(0.01)
        yield n
        n -= 1

async def main():
    async for number in countdown(3):   # async for zamiast for
        print(number)

asyncio.run(main())   # 3, 2, 1
```

Funkcja `async def`, w której jest `yield`, nie zwraca korutyny, tylko obiekt *async generator*.
Przechodzisz po nim pętlą `async for` — wolno jej użyć tylko wewnątrz `async def`.

## Krok po kroku: kto kiedy pracuje

```python
async def numbers():
    for number in [1, 2, 3]:
        print(f"  generator: przygotowuję {number}")
        await asyncio.sleep(0.01)
        yield number
    print("  generator: koniec")

async def main():
    async for number in numbers():
        print(f"main: dostałem {number}")

asyncio.run(main())
#   generator: przygotowuję 1
# main: dostałem 1
#   generator: przygotowuję 2
# main: dostałem 2
#   generator: przygotowuję 3
# main: dostałem 3
#   generator: koniec
```

| krok | `main` | generator |
|---|---|---|
| 1 | `async for` prosi o pierwszy element | rusza od początku: przygotowuje 1, czeka, `yield 1` — zamiera |
| 2 | dostaje 1 i wypisuje | stoi na `yield` |
| 3 | prosi o kolejny element | budzi się za `yield`: przygotowuje 2, `yield 2` |
| 4–6 | to samo dla 2 i 3 | |
| 7 | prosi o kolejny element | pętla się kończy, `koniec` — `async for` kończy pracę |

Generator pracuje tylko wtedy, gdy ktoś poprosi o element — i dokładnie tyle, żeby ten jeden
element przygotować. Po `break` nie pracuje wcale:

```python
async def main():
    async for number in numbers():
        print(f"main: dostałem {number}")
        if number == 2:
            break
    print("main: dalej bez generatora")

asyncio.run(main())
#   generator: przygotowuję 1
# main: dostałem 1
#   generator: przygotowuję 2
# main: dostałem 2
# main: dalej bez generatora        <- trójki nikt nie przygotował
```

To jest **leniwość**: nic nie dzieje się na zapas. Przy prawdziwym API znaczy to: żadnych zbędnych zapytań.

## Wyrażenia listowe i łączenie generatorów

```python
async def main():
    print([n async for n in countdown(3)])                 # [3, 2, 1]
    print([n async for n in countdown(5) if n % 2 == 1])   # [5, 3, 1]

# generator, który przetwarza inny generator
async def squares(source):
    async for number in source:
        yield number * number

async def main2():
    return [n async for n in squares(countdown(3))]        # [9, 4, 1]
```

Generatory łączą się w potok: każdy bierze element z poprzedniego, przetwarza go i od razu oddaje dalej.

## `anext()` — jeden element naraz

Wbudowana funkcja `anext()` (asynchroniczny odpowiednik `next()`) pobiera jeden element:

```python
async def main():
    gen = countdown(2)
    print(await anext(gen))          # 2
    print(await anext(gen))          # 1
    print(await anext(gen, "koniec"))
    # koniec — wartość domyślna, gdy elementów brak
    await anext(gen)                 # bez domyślnej: StopAsyncIteration
```

## Kiedy wykonuje się kod generatora

Jak w zwykłych generatorach, samo wywołanie `countdown(3)` **niczego nie uruchamia** — nawet
sprawdzania argumentów:

```python
async def repeat(word, times):
    if times < 0:
        raise ValueError("times nie może być ujemne")
    for _ in range(times):
        yield word

gen = repeat("hej", -1)       # bez błędu! ciało jeszcze nie ruszyło

async def main():
    return [w async for w in gen]

asyncio.run(main())
# ValueError: times nie może być ujemne —
# dopiero przy pierwszym elemencie
```

## Asynchroniczny iterator jako klasa

Pod spodem `async for` woła dwie metody: `__aiter__()` (zwraca iterator) i `await __anext__()`
(zwraca kolejny element albo zgłasza `StopAsyncIteration`). Generator to skrót, który pisze je za Ciebie:

```python
class Ticker:
    def __init__(self, count):
        self.count = count

    def __aiter__(self):
        return self

    async def __anext__(self):
        if self.count == 0:
            raise StopAsyncIteration
        await asyncio.sleep(0.01)
        self.count -= 1
        return "tik"

async def main():
    return [t async for t in Ticker(3)]   # ['tik', 'tik', 'tik']
```

## Typowe błędy

**`for` zamiast `async for`:**

```python
# ❌ TypeError: 'async_generator' object is not iterable
for number in countdown(3):
    print(number)

# ✅ wewnątrz async def
async for number in countdown(3):
    print(number)
```

**`await` na generatorze** — generator to nie korutyna; nie ma jednego wyniku, na który można poczekać:

```python
# ❌ TypeError: 'async_generator' object can't be awaited
numbers = await countdown(3)
# ✅ wszystkie elementy
numbers = [n async for n in countdown(3)]
# ✅ albo jeden
first = await anext(countdown(3))
```

**`return wartość` w generatorze** — asynchroniczny generator oddaje dane tylko przez `yield`;
`return` wolno w nim napisać wyłącznie bez wartości:

```python
async def evens(source):
    found = []
    async for n in source:
        if n % 2 == 0:
            found.append(n)
            yield n
    # ❌ SyntaxError: 'return' with value in async generator
    return found

# ✅ koniec funkcji kończy generator
async def evens(source):
    async for n in source:
        if n % 2 == 0:
            yield n
```

**Czytanie całego źródła na zapas** — generator, który najpierw zbiera wszystko do listy, traci leniwość:
pierwszy element pojawia się dopiero wtedy, gdy przeczytane jest całe źródło.

```python
async def doubled(source):
    # ❌ wyczerpuje źródło przed pierwszym yield
    values = [x async for x in source]
    for x in values:
        yield x * 2

async def doubled(source):
    # ✅ każdy element od razu idzie dalej
    async for x in source:
        yield x * 2
```

## Zadanie: paginowane API

API oddaje dane stronami. Udawana korutyna `fetch_page(number)` zwraca listę elementów strony
o numerze `number` (numeracja od 1); strona za ostatnią jest pusta (`[]`). Testy zapisują, które
strony pobrano i ile elementów wydało źródło — liczy się nie tylko wynik, ale też to, żeby niczego
nie pobierać na zapas.

1. **`async def paginate(fetch_page)`** — asynchroniczny generator (`async def` + `yield`): pobiera
   strony 1, 2, 3… i oddaje ich elementy **po jednym**. Kończy na pierwszej pustej stronie — dalszych
   stron już nie pobiera. Dla stron `[[1, 2], [3]]` oddaje `1, 2, 3` i pobiera strony 1, 2, 3 (trzecia jest pusta).
   - Następną stronę pobiera dopiero wtedy, gdy konsument poprosi o element spoza pobranych stron:
     kto weźmie 2 elementy z dwuelementowej strony 1, ten nie spowoduje pobrania strony 2.
   - Fałszywe elementy (`0`, `None`, `False`) to zwykłe elementy — koniec oznacza tylko pusta strona.
   - Jeśli `fetch_page` zwróci coś innego niż listę (np. `None`, napis albo krotkę), zgłoś `TypeError`.
   - Wyjątki z `fetch_page` (np. `ConnectionError`) mają polecieć dalej — elementy z wcześniejszych
     stron zdążą już trafić do konsumenta.
2. **`async def take(source, n)`** — zwykła korutyna (bez `yield`), która zwraca listę pierwszych `n`
   elementów asynchronicznego źródła `source` — albo mniej, jeśli źródło skończy się wcześniej.
   `take(source, 3)` dla źródła `1, 2, 3, 4, 5` → `[1, 2, 3]`.
   - Nie pobieraj ani jednego elementu więcej, niż trzeba: przerwij pętlę zaraz po `n`-tym elemencie.
     Dla `n == 0` nie pobieraj nic i zwróć `[]`.
   - `n`, które nie jest typu `int` (np. `"2"`, `2.5`, `None`), → `TypeError`; `n < 0` → `ValueError`.
     Sprawdź to, zanim pobierzesz pierwszy element.
   - Gdy `source` nie nadaje się do `async for` (np. zwykła lista albo `None`), Python sam zgłosi
     `TypeError` — wystarczy go nie łapać.
3. **`async def batched(source, size)`** — asynchroniczny generator, który oddaje elementy źródła
   w listach po `size` kolejnych elementów; ostatnia lista może być krótsza. Dla `1, 2, …, 7`
   i `size=3` oddaje `[1, 2, 3]`, `[4, 5, 6]`, `[7]`. Puste źródło → żadnej listy.
   - Każdą listę oddawaj od razu, gdy się zapełni — nie czytaj źródła na zapas: żeby oddać pierwszą
     listę, wolno pobrać ze źródła tylko `size` elementów.
   - `size`, który nie jest typu `int`, → `TypeError`; `size < 1` → `ValueError`. W generatorze ten błąd
     poleci dopiero przy pobraniu pierwszego elementu — tak działają generatory, a testy na to pozwalają.
