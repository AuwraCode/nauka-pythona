## Podpowiedź 1

Największy baner ma wysokość którejś kamienicy — tej najniższej pod nim. Wystarczy więc dla każdej
kamienicy `i` znaleźć, jak daleko w lewo i w prawo sięgają kamienice nie niższe od niej: od
pierwszej niższej po lewej do pierwszej niższej po prawej. Pole to `heights[i] * szerokość`.
Szukanie tych granic pętlą w obie strony daje O(n²) — potrzebny jest sprytniejszy sposób.

## Podpowiedź 2

Granice znajdziesz w jednym przejściu ze **stosem** par `(start, wysokość)`, w których wysokości
rosną od dołu do góry; `start` to najdalszy indeks w lewo, od którego wszystkie kamienice aż do
bieżącej mają co najmniej tę wysokość. Gdy przychodzi kamienica niższa niż ta na wierzchu stosu,
zdejmuj wyższe pary — dla każdej zdejmowanej właśnie znalazła się prawa granica (bieżący indeks),
więc znasz już jej szerokość. Nowa kamienica przejmuje `start` ostatniej zdjętej pary, bo te
wyższe kamienice po lewej jej nie ograniczają. Każda para raz trafia na stos i raz z niego
schodzi — razem O(n).

## Podpowiedź 3

Na końcu dorzuć kamienicę o wysokości 0 (`heights + [0]` to nowa lista), żeby zdjąć ze stosu
wszystko, co na nim zostało.

```python
stack = []   # pary (start, wysokość), wysokości rosną
best = 0
for i, height in enumerate(heights + [0]):
    start = i
    while stack and stack[-1][1] >= height:
        index, top = stack.pop()
        best = max(best, ...)   # pole banera o wysokości top
        start = ...             # jak daleko w lewo sięga nowa?
    stack.append((start, height))
return best
```
