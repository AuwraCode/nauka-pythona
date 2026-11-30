## Podpowiedź 1

Każdy test ma ten sam układ: przygotuj stan (np. dodaj produkt przez `client.post(...)`), wykonaj jedno
żądanie, które testujesz, i sprawdź wynik przez `assert` — najpierw `response.status_code`, potem
`response.json()`. Zanim napiszesz test, zadaj sobie pytanie: czym różniłaby się odpowiedź zepsutej wersji?

## Podpowiedź 2

Dobieraj dane tak, żeby poprawny i błędny wynik się różniły. Nadpisanie ilości wyjdzie na jaw, gdy dodasz
ten sam produkt dwa razy (np. 2 i 3 sztuki → oczekuj 5). Liczenie produktów zamiast sztuk — gdy w koszyku
będą co najmniej dwa produkty po kilka sztuk, bo wtedy suma różni się od liczby produktów.

## Podpowiedź 3

W `test_delete_removes_item` sam kod 204 nie wystarczy — zepsuta wersja też go zwraca. Po `DELETE` wyślij
`client.get("/cart")` i sprawdź, że produktu nie ma w `["items"]`. W `test_delete_missing_returns_404`
usuń produkt, którego nigdy nie dodano, i sprawdź kod 404.
