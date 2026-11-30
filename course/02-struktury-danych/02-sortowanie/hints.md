## Podpowiedź 1

We wszystkich trzech funkcjach używaj `sorted()`, a nie `.sort()` — tylko wtedy lista wejściowa
zostaje nietknięta. W `median` środek posortowanej listy to indeks `len(ordered) // 2`; parzystość
długości sprawdzisz przez `len(ordered) % 2`.

## Podpowiedź 2

W `sort_words` napisz funkcję klucza, która zwraca dwa kryteria naraz: długość słowa i słowo
zamienione na małe litery. O słowa różniące się tylko wielkością liter nie musisz się martwić —
mają identyczny klucz, a sortowanie jest stabilne.

## Podpowiedź 3

W `leaderboard` klucz to para „punkty z minusem, imię”: `(-player[1], player[0])`. Najpierw w pętli
sprawdź, czy każde `player[1]` jest liczbą (`isinstance(..., (int, float))`). Na koniec przejdź pętlą
po posortowanej liście graczy i dopisuj do nowej listy same imiona (`player[0]`).
