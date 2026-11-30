# 03 — Funkcje i błędy

Funkcje od podszewki: argumenty, zasięg zmiennych, funkcje jako wartości — oraz obsługa
wyjątków, czyli co robić, gdy coś pójdzie nie tak.

Klasy pojawiają się tu tylko w jednym wzorcu — własnego wyjątku (`class MyError(Exception): ...`);
dokładnie omawia je moduł 04.

## Lekcje

1. `01-definiowanie-funkcji` — parametry, `return`, docstringi, adnotacje typów (przelicznik temperatur)
2. `02-argumenty` — argumenty domyślne i nazwane, `*args`, `**kwargs`, pułapka mutowalnej wartości domyślnej (sklep internetowy)
3. `03-zasieg` — zasięg zmiennych, `global`, `nonlocal`, domknięcia (liczniki, średnia, historia)
4. `04-funkcje-jako-obiekty` — przekazywanie funkcji, `lambda`, `sorted(key=...)`, `map` i `filter` (kalkulator, pipeline)
5. `05-wyjatki` — `try` / `except` / `else` / `finally`, łapanie konkretnych wyjątków (bezpieczne operacje)
6. `06-wlasne-wyjatki` — własne klasy wyjątków, `raise ... from ...` (bank)
7. `07-walidacja-danych` — walidacja danych wejściowych i czytelne komunikaty błędów (formularz rejestracji)
8. `08-dekoratory` — dekoratory funkcji: liczenie wywołań, pomiar czasu, ponawianie prób
