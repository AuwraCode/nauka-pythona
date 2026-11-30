## Podpowiedź 1

Idź po wymaganiach z zadania w podanej kolejności. Dla każdego: dopisz jeden test, uruchom testy
(komunikat „Twoje testy oblewają Twój kod” = czerwono), dopisz tyle kodu, żeby przeszły, i dopiero
wtedy bierz następne wymaganie. Pierwsze kroki mogą być bardzo proste — `return 0` wystarcza
na pusty napis.

## Podpowiedź 2

Gdy pojawi się drugi separator, zamień najpierw nowe linie na przecinki:
`text.replace("\n", ",").split(",")` — dostaniesz listę kawałków. Każdy kawałek zamień przez
`int()` (spacje wokół liczby nie przeszkadzają). Liczby ujemne zbierz najpierw do osobnej listy, a wyjątek
zgłoś dopiero wtedy, gdy lista nie jest pusta — inaczej komunikat wymieni tylko pierwszą.

## Podpowiedź 3

Szkielet gotowej funkcji:

```python
def sum_numbers(text):
    if not isinstance(text, str):
        raise TypeError(...)
    if not text.strip():
        return 0
    numbers = [int(part) for part in text.replace("\n", ",").split(",")]
    negatives = [...]
    if negatives:
        raise ValueError("liczby ujemne są niedozwolone: " + ...)
    return sum(...)   # tylko liczby <= 1000
```

W testach nie zapomnij o granicy 1000 i o komunikacie z co najmniej dwiema liczbami ujemnymi.
