## Podpowiedź 1

Zacznij od `__init__` obu klas i od `__repr__`: f-string z `!r` przy każdym atrybucie, np.
`f"Song({self.title!r}, ...)"`. W `__str__` rozbij sekundy na pełne minuty i resztę przez `//` i `%`
(jak w module 01), a resztę wstaw do f-stringa jako `{rest:02}`.

## Podpowiedź 2

`__eq__` i `__lt__` zaczynają się tak samo: `if not isinstance(other, Song): return NotImplemented`.
Potem porównaj krotki: w `__eq__` wszystkie trzy atrybuty obu utworów, a w `__lt__` krotki
`(seconds, title)` — pierwszy element decyduje, drugi rozstrzyga remis. `!=` i `>` Python wyliczy sam.

## Podpowiedź 3

`Playlist.__len__` zwraca po prostu `len(self.songs)` — `bool(playlist)` zadziała wtedy samo.
W `longest()` dla pustej listy zgłoś `ValueError`, a w pozostałych przypadkach zwróć `max(self.songs)`
— `max` porówna utwory Twoim `__lt__`.
