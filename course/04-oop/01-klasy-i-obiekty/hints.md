## Podpowiedź 1

W `__init__` zapisz wszystko w atrybutach przez `self.`: `self.owner = owner` i tak dalej. Pustą listę
historii też utwórz właśnie tutaj (`self.history = []`), a nie w ciele klasy — inaczej wszystkie konta
będą dzieliły jedną listę. Saldo początkowe sprawdź, zanim cokolwiek zapiszesz.

## Podpowiedź 2

W `deposit` i `withdraw` najpierw sprawdź kwotę: typ przez `isinstance(amount, (int, float))`, potem
`amount <= 0`. W `withdraw` dodatkowo `amount > self.balance` → `raise ValueError(...)` — zanim cokolwiek
odejmiesz. Dopiero po wszystkich sprawdzeniach zmień `self.balance`, dopisz krotkę do `self.history`
i zwróć `self.balance`. Wspólną walidację kwoty możesz wydzielić do osobnej metody.

## Podpowiedź 3

W `transfer` sprawdź najpierw `isinstance(other, BankAccount)`, potem `other is self`, a na końcu wywołaj
`self.withdraw(amount)` i `other.deposit(amount)` — w tej kolejności. Gdy wypłata zgłosi wyjątek,
wpłata w ogóle się nie wykona, więc oba konta zostaną bez zmian.
