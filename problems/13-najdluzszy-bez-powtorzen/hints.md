## Podpowiedź 1

Zamiast sprawdzać każdy fragment osobno, przesuwaj po napisie „okno”: prawy brzeg idzie znak po
znaku aż do końca, a lewy przesuwa się do przodu tylko wtedy, gdy w oknie pojawi się powtórzenie.
W oknie zawsze są same różne znaki, więc wystarczy zapamiętać najdłuższe okno, jakie się trafiło.

## Podpowiedź 2

Słownik `last_seen` niech pamięta, pod jakim indeksem każdy znak wystąpił ostatnio. Gdy nowy znak był
już widziany **wewnątrz** okna, lewy brzeg przeskakuje tuż za tamto wystąpienie. Wystąpienie sprzed
lewego brzegu nic nie znaczy — sprawdź to na `"abba"`: przy drugim `a` okno to `"b"`, a pierwsze `a`
jest już poza nim.

```text
znak  indeks  lewy brzeg  okno  rekord
a     0       0           a     a
b     1       0           ab    ab
b     2       2           b     ab
a     3       2           ba    ab  (remis - zostaje wcześniejszy)
```

Rekord zmieniaj tylko wtedy, gdy okno jest **dłuższe** od dotychczasowego — remis zostawi fragment
znaleziony wcześniej.

## Podpowiedź 3

```python
last_seen = {}
start = 0
best_start, best_length = 0, 0
for index, char in enumerate(text):
    if last_seen.get(char, -1) >= start:   # powtórzenie w oknie
        start = ...
    last_seen[char] = index
    length = ...
    if length > best_length:
        ...
return text[...]
```
