## Podpowiedź 1

Napisz fixture, który robi dwie podmiany przez `monkeypatch.setattr`: `target.today` na funkcję
zwracającą stałą datę (np. `datetime.date(2026, 3, 9)`) i `target.send_sms` na nowy `Mock()`.
Niech zwraca mocka — testy będą sprawdzać jego wywołania. Daty faktur licz od tej stałej daty,
a nie od prawdziwego `date.today()`.

## Podpowiedź 2

Każdy warunek z opisu to osobny test: faktura na jutro (sprawdź wynik i dokładne argumenty
`send_sms`), faktura opłacona, faktura z terminem dziś, po terminie i pojutrze (wtedy
`assert_not_called()`), kilka faktur na jutro w jednej liście. Błąd bramki zasymulujesz,
ustawiając mockowi `side_effect`.

## Podpowiedź 3

Test błędu bramki może wyglądać tak — dwie faktury na jutro, pierwszy SMS się nie udaje:

```python
def test_gateway_error_skips_only_that_invoice(sms):
    sms.side_effect = [ConnectionError("bramka nie odpowiada"), None]
    invoices = [...]   # dwie nieopłacone faktury z terminem jutro
    assert target.remind_unpaid(invoices) == [...]   # tylko druga
    assert sms.call_count == 2
```
