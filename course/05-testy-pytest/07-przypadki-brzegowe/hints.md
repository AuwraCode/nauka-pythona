## Podpowiedź 1

Zrób dwie tabelki `parametrize` (po jednej na funkcję) i dwa testy z `pytest.raises(TypeError)`.
Potem przejdź po ściądze z lekcji: przy każdej kategorii (nic, jeden, granice, znak, wielkość,
typy, tekst) dopisz co najmniej jeden wiersz i komentarz, co on sprawdza.

## Podpowiedź 2

Dla `format_thousands` wyobraź sobie, jak ktoś napisałby ją „ręcznie”: pętlą po grupach trzech
cyfr albo krojeniem napisu `str(n)`. Gdzie taki kod się pomyli? Sprawdź zero, liczby tuż przed
i tuż po pierwszej spacji, grupy zaczynające się od zera, liczby ujemne o różnej liczbie cyfr
(także takie, w których wszystkie grupy są pełne) i ogromną liczbę, w której liczy się każda cyfra.
Pamiętaj, że `True` to dla Pythona też `int`.

## Podpowiedź 3

Dla `initials` dobierz nazwiska, które psują proste rozwiązania: kilka spacji pod rząd i spacje
na brzegach, tabulator, nazwisko z łącznikiem, imię zaczynające się od polskiej litery, tekst
pisany małymi literami, pusty napis. Przykładowe wiersze:

```python
("  Jan   Kowalski  ", "JK"),
("Maria Skłodowska-Curie", "MSC"),
```
