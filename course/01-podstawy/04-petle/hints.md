## Podpowiedź 1

W `sum_of_digits` zacznij od `n = abs(n)`. Potem w pętli `while n > 0` dodawaj ostatnią cyfrę
(`n % 10`) do akumulatora i ją obcinaj (`n //= 10`). W `collatz_steps` też przyda się `while`:
kręć się, dopóki `n != 1`, i licz obroty.

## Podpowiedź 2

W `fizzbuzz` przejdź pętlą `for i in range(1, n + 1)` i dopisuj wyniki do listy przez `append`.
Podzielność przez 15 sprawdzaj **przed** 3 i 5 — jak w lekcji o warunkach, wygrywa pierwszy
pasujący `if`. Liczbę na napis zamienisz przez `str(i)`.

## Podpowiedź 3

W `longest_streak` trzymaj dwie zmienne: długość bieżącej serii i najlepszy dotychczasowy wynik.
Jeśli element jest równy poprzedniemu, bieżąca seria rośnie o 1, a w przeciwnym razie zaczyna się
od 1. Najlepszy wynik aktualizuj w każdym obrocie, a nie tylko przy zmianie elementu — inaczej
zgubisz serię na końcu listy.
