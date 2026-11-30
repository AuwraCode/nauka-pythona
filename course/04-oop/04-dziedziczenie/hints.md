## Podpowiedź 1

Atrybut klasy to zwykłe przypisanie w ciele klasy, poza metodami: `role = "pracownik"`. W podklasach
nadpisz go tak samo. W `describe()` używaj `self.role` i `self.annual_salary()` — nie `Employee.role` —
wtedy kierownik sam pokaże swoją rolę i swoje zarobki. Kwotę sformatujesz jako `{kwota:.2f}`.

## Podpowiedź 2

Konstruktor podklasy zacznij od `super().__init__(name, monthly_salary)` — bez `self` w nawiasach.
Ten jeden wiersz ustawi `name` i `monthly_salary` i sprawdzi pensję. Potem zwaliduj i zapisz tylko to,
co nowe: `bonus` albo `months`. Dla `months` sprawdź najpierw typ (`isinstance(months, int)`), a potem zakres.

## Podpowiedź 3

`Manager.annual_salary()` zwraca `super().annual_salary() + self.bonus`. `Intern.annual_salary()`
nie potrzebuje `super()` — liczy wszystko po swojemu. W `total_payroll` dodawaj w pętli
`employee.annual_salary()` do akumulatora — każdy obiekt sam wie, jak policzyć swoje zarobki.
