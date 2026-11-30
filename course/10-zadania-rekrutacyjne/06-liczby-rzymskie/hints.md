## Podpowiedź 1

Do `to_roman` przygotuj listę par `(wartość, symbol)` od największej do najmniejszej — razem
z sześcioma parami odejmowania: `(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), …, (4, "IV"), (1, "I")`.
Wtedy wystarczy zachłannie brać największy symbol, który jeszcze mieści się w liczbie.

## Podpowiedź 2

Dla każdej pary `count, number = divmod(number, value)` mówi, ile razy dopisać symbol
i ile zostaje do rozpisania. Przy odczycie idź po znakach od lewej: jeśli symbol jest mniejszy
od następnego, odejmij jego wartość, w przeciwnym razie dodaj.

## Podpowiedź 3

Samo liczenie przepuści błędne napisy — z `"IIII"` wyjdzie 4, a z `"IC"` 99. Najprostsza walidacja:
policz liczbę, a potem sprawdź, czy `to_roman(liczba)` daje **dokładnie** ten sam napis. Wcześniej
odrzuć pusty napis i znaki spoza `IVXLCDM`, żeby nie dostać `KeyError` zamiast `ValueError`.
