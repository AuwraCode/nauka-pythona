## Podpowiedź 1

Nowa lista z liczbami różnymi od zera i zerami doklejonymi na końcu ma dobrą zawartość — ale
funkcja ma zmienić listę, którą dostała. Przypisanie `numbers = ...` wewnątrz funkcji tylko
przykleja nazwę do innej listy, a lista wywołującego zostaje bez zmian. Zmieniaj elementy
przez indeksy: `numbers[i] = ...`.

## Podpowiedź 2

Dwa wskaźniki: `i` przechodzi po wszystkich elementach, a `write` pokazuje miejsce, na które
trafi następna liczba różna od zera. Każdą taką liczbę wpisz pod `numbers[write]` i przesuń
`write` o jeden. `write` nigdy nie wyprzedza `i`, więc nadpisujesz tylko elementy, które już
przeczytano. Po pętli wszystkie miejsca od `write` do końca czekają na zera.

## Podpowiedź 3

```python
write = 0                      # tu trafi następna liczba różna od 0
for i in range(len(numbers)):
    if numbers[i] != 0:
        ...                    # wpisz ją pod indeks write
        write += 1
# zostały miejsca od write do końca listy — co na nich wpisać?
```
