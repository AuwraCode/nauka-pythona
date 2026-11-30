## Podpowiedź 1

Dwie rzeczy powtarzają się w kilku endpointach, więc wynieś je do funkcji pomocniczych w środku
`create_app` (widzą słownik `contacts`): szukanie kontaktu albo 404 i sprawdzanie, czy adres e-mail jest
wolny. Porównuj adresy po `.lower()` z obu stron.

## Podpowiedź 2

Sprawdzanie e-maila przy `PATCH` musi pominąć sam zmieniany kontakt — inaczej kontakt nie mógłby zostawić
własnego adresu. Pomoże parametr w stylu `owner_id`: konflikt jest tylko wtedy, gdy adres należy do kontaktu
o **innym** id. Wszystkie sprawdzenia wykonaj przed jakąkolwiek zmianą danych.

## Podpowiedź 3

W `PATCH` weź `changes = data.model_dump(exclude_unset=True)` — to słownik tylko z polami, które klient
przysłał. Jeśli jest w nim `"email"`, sprawdź adres, a potem zaktualizuj kontakt przez
`contact.update(changes)`. Pola `ContactUpdate` zapisz jak w `ContactIn`, ale z `| None`
i `Field(default=None, ...)`.
