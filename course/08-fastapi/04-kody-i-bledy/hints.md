## Podpowiedź 1

Kod sukcesu ustawiasz w dekoratorze: `@app.post("/accounts", status_code=201)` albo czytelniej
`status_code=status.HTTP_201_CREATED`; dla `DELETE` — `status.HTTP_204_NO_CONTENT`. Błędy zgłaszasz przez
`raise HTTPException(status_code=..., detail="...")` — `raise`, nie `return`.

## Podpowiedź 2

`get_account_or_404` to dwa kroki: jeśli `account_id not in accounts`, zgłoś `HTTPException` 404
z napisem z f-stringa; w przeciwnym razie zwróć `accounts[account_id]`. Każdy endpoint z `{account_id}`
zaczyna się od `account = get_account_or_404(accounts, account_id)` — dalszy kod wykona się tylko
dla istniejącego konta.

## Podpowiedź 3

Endpointy wpłaty i wypłaty przyjmują dwa parametry: `account_id: int` (ze ścieżki) i `data: Amount`
(z treści). W wypłacie przed odjęciem sprawdź `if data.amount > account["balance"]:` i zgłoś 409.
W usuwaniu sprawdź saldo, potem `del accounts[account_id]` — bez `return`, bo 204 nie ma treści.
