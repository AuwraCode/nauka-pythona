## Podpowiedź 1

Najpierw sprawdź dane, potem buduj wynik. W `unique_domains` typy elementów sprawdzisz przez
`all(isinstance(email, str) for email in emails)`, a złe adresy przez
`any(email.count("@") != 1 for email in emails)`. Dopiero potem jeden set comprehension:
`{... for email in emails}` — domena to `email.split("@")[1]` zamieniona na małe litery.

## Podpowiedź 2

W `letter_positions` zamień najpierw cały tekst na małe litery (indeksy się nie zmienią). Lista
indeksów jednej litery to `[i for i, char in enumerate(lowered) if char == letter]`. Wstaw ją jako
wartość do dict comprehension, które przechodzi po literach tekstu i pomija znaki niebędące literami
(`if letter.isalpha()` na końcu). Powtórzona litera nie zaszkodzi — trafi pod ten sam klucz.

## Podpowiedź 3

W `transpose` kolumna o numerze `i` to `[row[i] for row in matrix]`. Takich kolumn jest tyle,
ile elementów ma pierwszy wiersz, więc wynik to comprehension po `range(len(matrix[0]))`, które
w środku buduje kolejne kolumny. Pustą macierz obsłuż wcześniej, a różne długości wierszy wykryj przez
`any(len(row) != width for row in matrix)`.
