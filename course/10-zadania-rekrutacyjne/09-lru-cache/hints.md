## Podpowiedź 1

Potrzebujesz słownika (szybki dostęp po kluczu) i kolejności użycia jednocześnie. `OrderedDict`
daje oba: kolejność kluczy w nim to kolejność użycia — na początku najdawniej użyty, na końcu
najświeższy. Utwórz go w `__init__` jako atrybut instancji, żeby każdy cache miał własny.

## Podpowiedź 2

`self._data.move_to_end(key)` przesuwa klucz na koniec (najświeższy), a
`self._data.popitem(last=False)` usuwa i zwraca pierwszą parę (najdawniej użytą) — obie w O(1).
W `put` zapisz wartość, przesuń klucz na koniec i dopiero wtedy sprawdź, czy
`len(self._data) > self.capacity`.

## Podpowiedź 3

W `get` sprawdzaj obecność przez `key in self._data`, a nie przez porównanie wyniku `.get()`
z `None` — inaczej zapisane `None` pomylisz z brakiem klucza. `__contains__` zwraca samo
`key in self._data` (bez `move_to_end`), a `keys()` to `list(self._data)`.
