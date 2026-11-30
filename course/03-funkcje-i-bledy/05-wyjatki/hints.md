## Podpowiedź 1

W każdej funkcji zadaj sobie dwa pytania: **która linijka** może zgłosić wyjątek i **jaki**.
Do `try` wstaw tylko tę linijkę, a w `except` wymień tylko ten typ. W `safe_divide` to dzielenie
i `ZeroDivisionError`, w `sum_valid` — `int(text)` i `ValueError`. `TypeError` w obu funkcjach
ma polecieć dalej, więc go nie łap.

## Podpowiedź 2

W `sum_valid` pętla `for` obejmuje całe `try`: w `except ValueError` dopisz napis do listy odrzuconych,
a w `else` dodaj liczbę do sumy. Na końcu `return total, invalid`. W `safe_get` całą pętlę
`for key in path: data = data[key]` umieść w jednym `try`, a w `except` wymień krotkę
`(KeyError, IndexError, TypeError)` i zwróć `default`.

## Podpowiedź 3

`run_logged` ma cztery bloki: w `try` tylko wywołanie `func()`; w `except ValueError as error` wpis
z komunikatem (`f"błąd: {error}"`) i zwrot `None`; w `else` wpis `"sukces"` i zwrot wyniku; w `finally`
wyłącznie wpis `"koniec"`, bez `return`. Sprawdzenie `callable(func)` zrób jeszcze przed wpisem
`"start"`. `finally` wykona się także wtedy, gdy wcześniej padło `return` albo poleciał inny wyjątek.
