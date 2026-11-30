# 05 — Testy (pytest)

W tym module to Ty piszesz testy. Plik z edytora jest modułem testów: importuje testowany kod
z modułu `target` (go nie widać — testuje się według opisu w zadaniu) i definiuje funkcje `test_*`.
`test_solution.py` to sprawdzarka: zawiera poprawną implementację i kilka zepsutych — kopii
z jedną realistyczną zmianą (`mutant(stary, nowy)`) — i wbudowanym fixture'em `pytester`
uruchamia Twoje testy na każdej z nich. Lekcja jest zaliczona, gdy testy przechodzą na poprawnej
implementacji, a każdą zepsutą oblewa co najmniej jeden test. Komunikaty wskazują oblany test
(z przyciskiem do linii w edytorze) albo opisują błąd, którego testy jeszcze nie łapią.
W lekcji o TDD implementacja i testy są w jednym pliku: implementację sprawdzają testy ukryte,
a testy — te same zepsute wersje, dopisywane na końcu pliku zamiast Twojej funkcji.

## Lekcje

1. `01-pierwsze-testy` — `assert`, nazewnictwo, co sprawdza dobry test (lata przestępne i dni w miesiącu)
2. `02-parametryzacja` — `@pytest.mark.parametrize`, `pytest.param`, klasy i granice (`slugify`)
3. `03-wyjatki-w-testach` — `pytest.raises`, parametr `match`, `excinfo` (`parse_time`)
4. `04-fixture` — fixture'y, `yield`, `tmp_path`, zasięg fixture'ów (`TodoList` zapisywana w pliku)
5. `05-mockowanie` — `monkeypatch`, `unittest.mock` (przypomnienia SMS: podmiana zegara i bramki)
6. `06-tdd` — test-driven development: czerwony → zielony → refaktoryzacja (kalkulator `sum_numbers`)
7. `07-przypadki-brzegowe` — systematyczne szukanie przypadków brzegowych (`format_thousands`, `initials`)
