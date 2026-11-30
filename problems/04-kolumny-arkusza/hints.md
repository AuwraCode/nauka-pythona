## Podpowiedź 1

Zacznij od `column_number` — to jak czytanie liczby cyfra po cyfrze. Dla `"472"` wynik rośnie
tak: `4`, potem `4 * 10 + 7 = 47`, potem `47 * 10 + 2 = 472`. Tutaj mnożysz przez 26, a „cyfrą”
jest wartość litery: `ord(letter) - ord("A") + 1`, czyli od 1 do 26.

## Podpowiedź 2

W `column_name` buduj nazwę od ostatniej litery. Gdyby litery miały wartości od 0 do 25,
ostatnia byłaby równa `number % 26`, a pozostałe opisywałoby `number // 26`. Tu wartości idą
od 1 do 26, więc przed każdym krokiem odejmij od `number` jedynkę — dzięki temu `Z` (26) nie
zamieni się w „zero z przeniesieniem”. Powtarzaj, dopóki `number` jest większe od zera.

## Podpowiedź 3

```python
name = ""
while number > 0:
    number -= 1
    letter = chr(ord("A") + ...)
    name = letter + name   # nowa litera trafia na początek
    number = ...
return name
```
