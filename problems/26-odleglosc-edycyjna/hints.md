## Podpowiedź 1

Rozbij zadanie na mniejsze: niech `d[i][j]` to odległość między pierwszymi `i` znakami `first`
a pierwszymi `j` znakami `second`. Brzegi są proste — z `i` znaków do pustego napisu prowadzi `i`
usunięć, a z pustego napisu do `j` znaków `j` wstawień. Szukany wynik to
`d[len(first)][len(second)]`.

## Podpowiedź 2

Spójrz na ostatnie znaki obu prefiksów: `first[i - 1]` i `second[j - 1]`. Jeśli są równe, nic
z nimi nie trzeba robić: `d[i][j] = d[i - 1][j - 1]`. Jeśli są różne, ostatnią operacją było
usunięcie (`d[i - 1][j]`), wstawienie (`d[i][j - 1]`) albo zamiana (`d[i - 1][j - 1]`) — weź
najmniejszą z tych trzech wartości i dodaj 1. Tabela dla `"kot"` → `"kto"` (wiersze to prefiksy
`"kot"`, kolumny — prefiksy `"kto"`, wynik w prawym dolnym rogu):

|  | `""` | `k` | `t` | `o` |
|---|---|---|---|---|
| `""` | 0 | 1 | 2 | 3 |
| `k` | 1 | 0 | 1 | 2 |
| `o` | 2 | 1 | 1 | 1 |
| `t` | 3 | 2 | 1 | **2** |

## Podpowiedź 3

Wypełniaj tabelę wiersz po wierszu — wtedy pola, z których korzystasz, są już policzone.

```python
rows, cols = len(first) + 1, len(second) + 1
d = [[0] * cols for _ in range(rows)]   # nie [[0] * cols] * rows!
for i in range(rows):
    d[i][0] = i
for j in range(cols):
    d[0][j] = j
for i in range(1, rows):
    for j in range(1, cols):
        if first[i - 1] == second[j - 1]:
            d[i][j] = ...
        else:
            d[i][j] = 1 + min(..., ..., ...)
```

W `closest_word` porównuj kandydatów krotkami `(odległość, słowo)`: mniejsza krotka wygrywa,
a przy tej samej odległości o kolejności decyduje alfabet.
