## Podpowiedź 1

Zależności to zwykłe funkcje: `get_settings` zwraca `Settings()`, `get_today` — `date.today()`.
W `require_api_key` najpierw sprawdź `x_api_key is None` (401), potem `x_api_key != settings.api_key` (403).
Parametry `pagination` zapisz jak w lekcji o parametrach: `limit: Annotated[int, Query(ge=1, le=50)] = 10`.

## Podpowiedź 2

Endpoint dostaje wynik zależności przez parametr z `Depends`, np.
`page: Annotated[Page, Depends(pagination)]` albo `today: Annotated[date, Depends(get_today)]`.
Klucza nie trzeba odbierać jako wartości — wystarczy `dependencies=[Depends(require_api_key)]`
w dekoratorze `@app.post(...)`, obok `status_code` i `response_model`.

## Podpowiedź 3

Stronę wytniesz wycinkiem `items[page.offset : page.offset + page.limit]`. W `/announcements/active`
najpierw zostaw ogłoszenia spełniające `item["starts"] <= today <= item["ends"]` (daty z modelu to obiekty
`date`, więc da się je porównywać), a dopiero potem wytnij stronę.
