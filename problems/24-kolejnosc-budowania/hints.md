## Podpowiedź 1

Najpierw zbierz wszystkie moduły — klucze słownika i wszystko z list zależności. Dla każdego modułu
policz, ilu jego zależności jeszcze nie zbudowano, a dla każdej zależności zapisz, kto na nią czeka
(przyda się `defaultdict(list)`). Moduły z licznikiem 0 można budować od razu.

## Podpowiedź 2

Powtarzaj: spośród gotowych modułów weź alfabetycznie pierwszy (`min()` na zbiorze gotowych), dopisz
go do wyniku i zmniejsz licznik u każdego modułu, który na niego czekał — kto dojdzie do zera, staje
się gotowy. Zwykła kolejka „kto pierwszy, ten lepszy” tu nie wystarczy: moduł, który stał się gotowy
później, może mieć nazwę wcześniejszą w alfabecie. Dla `{"b": [], "c": [], "a": ["b"]}`:

```text
krok  gotowe                      budujemy  wynik
1     b, c                        b         ['b']
2     a (po zbudowaniu b), c      a         ['b', 'a']
3     c                           c         ['b', 'a', 'c']
```

Gdy gotowych zabraknie, a nie wszystkie moduły trafiły do wyniku, reszta czeka na siebie w kółko —
to cykl.

## Podpowiedź 3

```python
modules = set()
missing = defaultdict(int)       # moduł -> ile zależności czeka
needed_by = defaultdict(list)    # zależność -> kto na nią czeka
for module, needs in dependencies.items():
    ...
ready = {module for module in modules if missing[module] == 0}
order = []
while ready:
    module = min(ready)
    ready.remove(module)
    order.append(module)
    for waiting in needed_by[module]:
        ...
return order if ... else None
```
