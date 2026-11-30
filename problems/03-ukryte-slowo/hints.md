## Podpowiedź 1

Sprawdzenie `letter in text` dla każdej litery osobno nie wystarczy: gubi kolejność
(`"tok"` przeszłoby dla `"kolorowy tort"`) i nie liczy powtórzeń. Pamiętaj, której litery
słowa szukasz w danej chwili, i przechodź przez tekst tylko do przodu.

## Podpowiedź 2

Dwa wskaźniki: pętla idzie po znakach `text`, a licznik `found` mówi, ile pierwszych liter
`word` już się znalazło. Gdy bieżący znak to `word[found]`, zwiększ `found`. Branie pierwszego
pasującego znaku nigdy nie szkodzi — zostawia najwięcej tekstu na kolejne litery. Uważaj tylko,
żeby nie sięgać po `word[found]`, gdy całe słowo już się znalazło.

## Podpowiedź 3

```python
found = 0
for char in text:
    if found < len(word) and char == ...:
        found += 1
return ...   # kiedy słowo jest ukryte?
```
