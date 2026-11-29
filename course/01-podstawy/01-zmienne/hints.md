## Podpowiedź 1

Każda z funkcji to tylko kilka linijek. Zacznij od `gross_price`: policz wynik, zapisz go
w zmiennej i oddaj przez `return`. Nie zapomnij o `round(wartość, 2)`.

## Podpowiedź 2

Typ sprawdzisz przez `isinstance(amount, (int, float))` albo `isinstance(text, str)`.
Jeśli warunek **nie** jest spełniony, zgłoś błąd: `raise TypeError("...")`.
Kwotę sformatujesz f-stringiem z `:.2f` w klamrach.

## Podpowiedź 3

W `parse_amount` najpierw usuń spacje z brzegów (`.strip()`), potem zamień przecinek na kropkę
(`.replace(",", ".")`), a na końcu przekaż wynik do `float()`.
W `receipt_line` wywołaj `gross_price(net, vat_rate)`, wynik przekaż do `format_pln`
i połącz z nazwą: `f"{name}: {...}"`.
