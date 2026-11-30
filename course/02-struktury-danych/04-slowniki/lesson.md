# Słowniki

Lista odpowiada na pytanie „co jest pod numerem 3?”. Słownik (`dict`) odpowiada na pytanie „co jest
pod nazwą `"chleb"`?”. Przechowuje pary **klucz → wartość** i pozwala błyskawicznie znaleźć wartość
po kluczu — bez przeszukiwania wszystkiego po kolei.

## Tworzenie, odczyt i zmiana

```python
prices = {"chleb": 4.5, "mleko": 3.2}
prices["chleb"]          # 4.5
prices["masło"] = 7.0    # dodanie nowej pary
# nadpisanie istniejącej — klucze się nie powtarzają
prices["chleb"] = 4.99
prices                   # {'chleb': 4.99, 'mleko': 3.2, 'masło': 7.0}
len(prices)              # 3
del prices["mleko"]      # {'chleb': 4.99, 'masło': 7.0}
empty = {}
```

Słownik pamięta kolejność dodawania kluczy, ale dwa słowniki z tymi samymi parami są równe niezależnie
od kolejności: `{"b": 1, "a": 2} == {"a": 2, "b": 1}` to `True`.

Operator `in` sprawdza **klucze**, nie wartości:

```python
"chleb" in prices            # True
4.99 in prices               # False — 4.99 to wartość, a nie klucz
4.99 in prices.values()      # True
```

## Brakujący klucz i `get()`

Odczyt nieistniejącego klucza przez nawiasy kwadratowe kończy się błędem:

```python
prices["kawa"]               # KeyError: 'kawa'
```

`get()` nie zgłasza błędu — zwraca `None` albo podaną wartość domyślną:

```python
prices.get("kawa")           # None
prices.get("kawa", 0)        # 0
prices.get("chleb", 0)
# 4.99 — klucz istnieje, więc domyślna wartość nie ma znaczenia
```

Usuwać można też przez `pop`, który zwraca usuniętą wartość. Z drugim argumentem nie zgłasza błędu
dla brakującego klucza:

```python
prices = {"chleb": 4.5, "mleko": 3.2}
prices.pop("chleb")          # 4.5, prices == {'mleko': 3.2}
prices.pop("kawa")           # KeyError: 'kawa'
prices.pop("kawa", None)     # None — bez błędu
```

## Iteracja: klucze, wartości i pary

```python
prices = {"chleb": 4.99, "masło": 7.0}
for product in prices:          # same klucze: chleb, masło
    ...
for price in prices.values():   # same wartości: 4.99, 7.0
    ...
# pary — rozpakowane od razu w nagłówku pętli
for product, price in prices.items():
    ...
list(prices.items())            # [('chleb', 4.99), ('masło', 7.0)]
```

`items()` daje krotki `(klucz, wartość)`, więc przydaje się rozpakowanie z poprzedniej lekcji.
Słownik zbudujesz też z dwóch list: `dict(zip(["a", "b"], [1, 2]))` → `{'a': 1, 'b': 2}`.

## Zliczanie — krok po kroku

Najczęstszy wzorzec ze słownikami: klucz to „co liczymy”, a wartość to „ile razy”.

```python
counts = {}
for vote in ["tak", "nie", "tak"]:
    counts[vote] = counts.get(vote, 0) + 1
```

| obrót | `vote` | `counts.get(vote, 0)` | `counts` po obrocie |
|---|---|---|---|
| 1 | `"tak"` | `0` — klucza jeszcze nie ma | `{'tak': 1}` |
| 2 | `"nie"` | `0` | `{'tak': 1, 'nie': 1}` |
| 3 | `"tak"` | `1` | `{'tak': 2, 'nie': 1}` |

`get(vote, 0)` załatwia oba przypadki naraz: pierwsze wystąpienie (brak klucza → `0`) i kolejne.

Przy zliczaniu słów przyda się `strip` z argumentem — usuwa z brzegów **wszystkie** podane znaki,
w dowolnej kolejności:

```python
"Hej!".strip("!")          # 'Hej'
"...hej,".strip(".,")      # 'hej'
"?!".strip(".,!?;:")       # '' — nic nie zostało
```

## Klucze muszą być niezmienne

Kluczem może być napis, liczba, `bool`, `None` albo krotka — ale **nie lista**. Słownik znajduje
klucz po jego „odcisku” (hashu), a lista może się zmienić, więc jej odcisk nie byłby trwały:

```python
{(0, 0): "start"}
# w porządku — krotka jest niezmienna
{[0, 0]: "start"}
# TypeError: cannot use 'list' as a dict key (unhashable type: 'list')
```

Wartości mogą być dowolne — także listy i inne słowniki.

## Kopia a referencja — jak w listach

`new = old` nie kopiuje słownika, tylko dodaje mu drugą nazwę. Kopię zrobi `old.copy()` albo
`dict(old)`:

```python
original = {"a": 1}
alias = original
backup = original.copy()
alias["b"] = 2
original      # {'a': 1, 'b': 2} — zmiana przez alias
backup        # {'a': 1}
```

## Zmiana słownika w trakcie iteracji

W trakcie pętli po słowniku nie wolno dodawać ani usuwać kluczy:

```python
stock = {"jabłka": 5, "gruszki": 0, "śliwki": 2}
for product in stock:
    if stock[product] == 0:
        del stock[product]
        # RuntimeError: dictionary changed size during iteration
```

Rozwiązanie: iteruj po kopii kluczy (`for product in list(stock):`) albo zbuduj nowy słownik.

## Typowe błędy

**Odczyt przez `[]` klucza, którego może nie być:**

```python
points = {"Ala": 3}
points["Bartek"] + 1               # ❌ KeyError: 'Bartek'
points.get("Bartek", 0) + 1        # ✅ 1
```

**`in` na słowniku szuka wartości** — a sprawdza tylko klucze:

```python
capitals = {"Polska": "Warszawa"}
"Warszawa" in capitals             # ❌ False
"Warszawa" in capitals.values()    # ✅ True
```

**Pętla bez `items()`** — sama pętla po słowniku daje klucze, a nie pary:

```python
# ❌ ValueError: too many values to unpack
for product, price in prices:
    ...
# ✅
for product, price in prices.items():
    ...
```

**Usuwanie kluczy podczas iteracji** — `RuntimeError`; iteruj po `list(słownik)`:

```python
for product in stock:          # ❌ RuntimeError przy pierwszym del
    ...
for product in list(stock):    # ✅ lista kluczy to osobny obiekt
    ...
```

**Zmiany „na kopii”, która nie jest kopią** — funkcja zmienia słownik wywołującego:

```python
def add_bonus(points):
    result = points          # ❌ ten sam słownik pod drugą nazwą
    result["bonus"] = 10
    return result

def add_bonus(points):
    result = points.copy()   # ✅ nowy słownik — points zostaje bez zmian
    result["bonus"] = 10
    return result
```

## Zadanie

Napisz trzy funkcje. Żadna nie może zmieniać słowników, które dostaje — testy to sprawdzają.

1. **`count_words(text)`** — słownik: słowo → liczba wystąpień. Słowa to kawałki z `text.split()`
   (bez argumentu), zamienione na małe litery i oczyszczone z brzegów ze znaków `.,!?;:`
   (`strip(".,!?;:")`). Kawałek, z którego po oczyszczeniu nic nie zostaje (np. samo `"!"`),
   pomiń. Znaki w środku słowa zostają: `"x-men"` to jedno słowo.
   `count_words("Ala ma kota, a kot ma Alę.")` →
   `{"ala": 1, "ma": 2, "kota": 1, "a": 1, "kot": 1, "alę": 1}`.
   Pusty tekst albo same spacje → `{}`. Argument, który nie jest napisem → `TypeError`.
2. **`invert(mapping)`** — nowy słownik z zamienionymi kluczami i wartościami:
   `invert({"pl": "Polska", "de": "Niemcy"})` → `{"Polska": "pl", "Niemcy": "de"}`.
   - Jeśli ta sama wartość występuje pod dwoma kluczami, odwrócenie nie byłoby jednoznaczne → `ValueError`.
   - Wartość, która nie może być kluczem (np. lista), → `TypeError` — Python zgłosi go sam.
   - Argument, który nie jest słownikiem (np. `None` albo lista par) → `TypeError`.
3. **`update_stock(stock, changes)`** — `stock` to stan magazynu (produkt → ilość), a `changes` to
   zmiany (produkt → o ile zmienić; dodatnie to dostawa, ujemne to sprzedaż). Zwróć **nowy** słownik
   ze stanem po zmianach:
   `update_stock({"jabłka": 5, "gruszki": 2}, {"jabłka": 3, "śliwki": 10})` →
   `{"jabłka": 8, "gruszki": 2, "śliwki": 10}`.
   - Produktu, którego nie ma w `stock`, jest na razie `0` sztuk.
   - Jeśli po zmianie stan produktu wynosi `0`, usuń go z wyniku (dotyczy też nowego produktu ze zmianą `0`):
     `update_stock({"jabłka": 5, "gruszki": 2}, {"jabłka": -5})` → `{"gruszki": 2}`,
     `update_stock({}, {"x": 0})` → `{}`.
   - Jeśli stan któregoś produktu spadłby poniżej zera → `ValueError`. Nawet wtedy `stock` musi zostać
     bez zmian — także gdy część zmian była poprawna.
   - Zawsze zwracaj nowy słownik, także gdy `changes` jest pusty.
   - `stock` albo `changes`, które nie są słownikami → `TypeError`.
