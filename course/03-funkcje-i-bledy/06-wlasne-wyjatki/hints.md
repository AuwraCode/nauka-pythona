## Podpowiedź 1

Zacznij od klas: w nawiasie stoi klasa bazowa, więc `BankError` zostaje przy `(Exception)`,
a pozostałe trzy zmień na `(BankError)`. W `parse_amount` najpierw sprawdź typ, potem w `try`
wywołaj `float(...)` na napisie bez spacji i z kropką zamiast przecinka, a w
`except ValueError as error:` zgłoś `InvalidAmountError(f"niepoprawna kwota: {text!r}") from error`.

## Podpowiedź 2

W `withdraw` trzymaj się kolejności z treści: typ kwoty, kwota dodatnia, konto, saldo. Brak konta
wykryjesz, czytając `accounts[name]` w `try` — `KeyError` zamień na `AccountNotFoundError` przez
`raise ... from error`. Saldo zmieniaj dopiero na samym końcu, gdy wszystkie sprawdzenia przeszły —
wtedy przy błędzie nic się nie zmieni.

## Podpowiedź 3

W `transfer` przed wypłatą sprawdź dwie rzeczy, które `withdraw` sprawdzić nie może: czy `source` i
`target` to różne konta (zgłoś wtedy sam `BankError`) i czy `target` istnieje. Dopiero potem wywołaj
`withdraw(accounts, source, amount)` i dodaj kwotę do `target`. W `try_withdraw` wystarczy jeden
`except BankError as error:` — nazwę klasy błędu da `type(error).__name__`, a komunikat `str(error)`
albo samo `{error}` w f-stringu.
