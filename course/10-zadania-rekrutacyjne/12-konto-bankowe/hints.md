## Podpowiedź 1

Saldo trzymaj w „prywatnym” atrybucie `self._balance`, a na zewnątrz wystaw je przez `@property`
bez settera — wtedy `account.balance = 100` sam zgłosi `AttributeError`. Historię (`self._history`)
utwórz w `__init__`, żeby każde konto miało własną listę.

## Podpowiedź 2

Walidację kwoty wydziel do funkcji pomocniczej używanej przez `deposit`, `withdraw` i `transfer`.
`bool` sprawdź osobno — `isinstance(True, int)` zwraca `True`:
`if isinstance(amount, bool) or not isinstance(amount, int): raise TypeError(...)`.

## Podpowiedź 3

Najpierw wszystkie sprawdzenia, dopiero potem zmiany — wtedy nieudana operacja niczego nie psuje.
W `transfer` sprawdź typ `target`, `target is self`, kwotę i środki, a na końcu zmień oba salda
i dopisz `("transfer_out", ...)` nadawcy oraz `("transfer_in", ...)` odbiorcy. `history()` zwraca
kopię: `list(self._history)`.
