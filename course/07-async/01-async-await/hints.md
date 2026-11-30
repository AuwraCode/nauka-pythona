## Podpowiedź 1

Korutyna to zwykła funkcja z dopiskiem `async` przed `def`. Kurs pobierzesz przez
`rate = await get_rate(currency)` — bez `await` dostaniesz obiekt korutyny zamiast liczby
i mnożenie skończy się `TypeError`.

## Podpowiedź 2

W `convert` zachowaj kolejność: najpierw sprawdź typ (`isinstance(amount, (int, float))`) i znak kwoty,
potem obsłuż `"PLN"` (od razu `return`), a dopiero na końcu zapytaj o kurs.
`KeyError` dla nieznanej waluty nie wymaga żadnego kodu — wystarczy go nie łapać.

## Podpowiedź 3

W `wallet_value` po sprawdzeniu typu (`isinstance(wallet, dict)`) przejdź pętlą po `wallet.items()`
i dodawaj do sumy `await convert(amount, currency, get_rate)`; zacznij od `total = 0.0`.
`wallet_value_sync` to jedna linijka: `return asyncio.run(...)`, a w nawiasie wywołanie `wallet_value`.
