# Wszystkie podzbiory

Do pizzy można zamówić dowolny zestaw dodatków z karty — także żaden albo wszystkie naraz. Napisz
funkcję `subsets(items)`, która zwraca listę wszystkich podzbiorów listy `items`, każdy jako osobną
listę. Lista `n` elementów ma 2ⁿ podzbiorów, łącznie z pustym i z całą listą.

Kolejność jest ściśle określona. Podzbiory idą od najkrótszych do najdłuższych: najpierw pusty,
potem jednoelementowe, dwuelementowe i tak dalej. W każdym podzbiorze elementy stoją w tej samej
kolejności co w `items`. Podzbiory tej samej długości porównuj po pozycjach (indeksach) ich elementów
w `items`, jak słowa w słowniku: wcześniej idzie ten, którego pierwszy element stoi w `items`
wcześniej, przy tym samym pierwszym decyduje drugi, potem trzeci i tak dalej.

Każda pozycja liczy się osobno, nawet gdy wartości się powtarzają: dla `["a", "a"]` w wyniku są
dwa podzbiory `['a']`.

## Przykłady

```python
subsets([])                 # → [[]]
subsets([7])                # → [[], [7]]
subsets(["ser", "oliwki", "szynka"])
# → [[], ['ser'], ['oliwki'], ['szynka'], ['ser', 'oliwki'],
#    ['ser', 'szynka'], ['oliwki', 'szynka'],
#    ['ser', 'oliwki', 'szynka']]
subsets([3, 1, 2])          # liczy się pozycja, nie wartość
# → [[], [3], [1], [2], [3, 1], [3, 2], [1, 2], [3, 1, 2]]
subsets(["a", "a"])         # → [[], ['a'], ['a'], ['a', 'a']]
```

## Ograniczenia

- `0 ≤ len(items) ≤ 15`; elementy mogą być dowolnego typu.
- Oczekiwana złożoność: O(2ⁿ · n) — tyle elementów mają razem wszystkie podzbiory, więc szybciej
  się nie da.
