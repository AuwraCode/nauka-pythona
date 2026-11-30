## Podpowiedź 1

Posortowanie listy i szukanie dziury zadziała, ale sortowanie to O(n log n). Szybciej: wiadomo
dokładnie, jakie liczby **powinny** być na liście — wszystkie od `0` do `n`, gdzie
`n = len(numbers)`. Czym różni się suma tych liczb od sumy liczb, które są na liście?

## Podpowiedź 2

Suma `0 + 1 + … + n` ma gotowy wzór: `n * (n + 1) // 2`. Skąd on się bierze? Dodawaj liczby
parami z przeciwnych końców: `0 + n`, `1 + (n - 1)`, … — każda para daje `n`, a liczb jest
`n + 1`. Różnica między tą sumą a `sum(numbers)` to dokładnie brakujący numer, także gdy
brakuje `0` albo `n`.

## Podpowiedź 3

```python
n = len(numbers)
expected_total = ...   # suma wszystkich liczb od 0 do n
return ...
```
