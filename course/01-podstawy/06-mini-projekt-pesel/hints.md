## Podpowiedź 1

Zacznij od `is_valid_pesel` i sprawdzaj warunki po kolei, każdy z wczesnym `return False`:
typ (tu `TypeError`), długość, czy każdy znak jest cyfrą, cyfra kontrolna, data.
Cyfrę kontrolną policz pętlą `for i in range(10)`, sumując `int(pesel[i]) * WEIGHTS[i]`.

## Podpowiedź 2

Zakodowany miesiąc to `int(pesel[2:4])`. Sprawdzaj kolejne dodatki 80, 0, 20, 40, 60: jeśli
`zakodowany - dodatek` mieści się w 1–12, to jest właściwe stulecie (odpowiednio 1800, 1900, 2000, 2100,
2200), a rok to stulecie + `int(pesel[0:2])`. Jeśli żaden dodatek nie pasuje, numer jest niepoprawny.

## Podpowiedź 3

`pesel_gender` i `pesel_birth_date` niech zaczynają się od
`if not is_valid_pesel(pesel): raise ValueError(...)` — nie powtarzaj walidacji. Płeć to
`int(pesel[9]) % 2`, a datę złożysz f-stringiem `f"{year}-{month:02}-{day:02}"`.
