## Podpowiedź 1

Rozbij `text` na słowa i od razu porównaj ich liczbę z długością wzorca — `zip` po cichu
uciąłby dłuższą stronę. Potem idź parami (litera, słowo) i zapisuj w słowniku, jakie słowo
oznacza każda litera. Gdy litera wróci z innym słowem niż poprzednio, wzorzec nie pasuje.

## Podpowiedź 2

Sam słownik `litera → słowo` przepuści `"ab"` i `"bum bum"`: `a` oznacza `bum`, `b` też `bum`
i żadna litera nie zmieniła znaczenia. Potrzebny jest drugi słownik w odwrotną stronę,
`słowo → litera`. Dla każdej pary sprawdź oba: jeśli litera albo słowo ma już zapisaną inną
parę, zwróć `False`.

## Podpowiedź 3

```python
words = text.split()
if ...:           # liczba słów inna niż liczba liter
    return False
word_for = {}     # litera -> słowo
letter_for = {}   # słowo -> litera
for letter, word in zip(pattern, words):
    if ...:       # litera oznaczała już inne słowo
        return False
    if ...:       # słowo ma już inną literę
        return False
    word_for[letter] = word
    letter_for[word] = letter
return True
```
