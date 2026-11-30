# Kolejność budowania

Projekt składa się z modułów, a część z nich korzysta z innych. Słownik `dependencies` mówi, czego
potrzebuje każdy moduł: klucz to nazwa modułu, a wartość — lista modułów, które trzeba zbudować
przed nim. Moduł, który pojawia się tylko na listach zależności, też trzeba zbudować — sam niczego
nie potrzebuje.

Napisz funkcję `build_order(dependencies)`, która zwraca listę wszystkich modułów w kolejności
budowania: każdy moduł stoi po wszystkich swoich zależnościach. Takich kolejności bywa wiele, więc
obowiązuje reguła: w każdym kroku spośród modułów gotowych do budowy (wszystkie ich zależności są
już zbudowane) wybierz ten, którego nazwa jest alfabetycznie pierwsza. Dla pustego słownika zwróć
pustą listę.

Jeśli zależności tworzą cykl — na przykład `a` potrzebuje `b`, a `b` potrzebuje `a`, albo moduł
potrzebuje sam siebie — żadna kolejność nie istnieje i funkcja zwraca `None`.

## Przykłady

```python
build_order({"app": ["db", "log"], "db": ["config"],
             "log": ["config"]})
# → ['config', 'db', 'log', 'app']
build_order({"b": [], "c": [], "a": ["b"]})
# → ['b', 'a', 'c']  (po zbudowaniu b moduł a wyprzedza c)
build_order({"x": ["y"], "y": ["x"]})   # → None
build_order({})                         # → []
```

## Ograniczenia

- Najwyżej 1000 modułów i 10 000 zależności. Nazwy to niepuste napisy z małych liter od `a` do `z`;
  „alfabetycznie pierwsza” znaczy najmniejsza przy zwykłym porównaniu napisów, więc `"log"`
  wyprzedza `"login"`. Listy zależności nie zawierają powtórzeń.
- Wystarczy złożoność O(V² + E) dla V modułów i E zależności.
