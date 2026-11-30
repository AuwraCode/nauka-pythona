## Podpowiedź 1

Prawdziwe dane trzymaj w „prywatnych” atrybutach: `self._celsius` i `self._history`. Właściwość `celsius`
to para metod o tej samej nazwie: getter z `@property` (zwraca `self._celsius`) i setter z `@celsius.setter`.
W `__init__` najpierw utwórz pustą listę `self._history`, a dopiero potem napisz `self.celsius = celsius`
— to wywoła setter.

## Podpowiedź 2

W setterze `celsius` zachowaj kolejność: najpierw typ (`isinstance(value, bool) or not isinstance(value,
(int, float))` → `TypeError`), potem zakres (`not 5 <= value <= 30` → `ValueError`), a dopiero na końcu
zapisz `self._celsius = value` i dopisz wartość do `self._history`. Wtedy nieudana próba niczego nie zmienia.

## Podpowiedź 3

Getter `fahrenheit` tylko liczy wynik ze wzoru. Setter `fahrenheit` sprawdza typ, przelicza wartość
na stopnie Celsjusza i przypisuje wynik przez `self.celsius = ...` — walidację zakresu i wpis do historii
dostaje wtedy za darmo. Getter `history` zwraca `list(self._history)`; settera dla `history` nie pisz wcale.
