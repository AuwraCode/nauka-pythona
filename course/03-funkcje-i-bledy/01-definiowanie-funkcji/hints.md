## Podpowiedź 1

Adnotacje dopisujesz w nagłówku: `def to_celsius(value: float, unit: str) -> float:`. Test odczyta je
z `__annotations__`, ale sam Python błędnych danych przez nie **nie** odrzuci. Dlatego w ciele funkcji
najpierw sprawdź typy (`isinstance`, z osobnym warunkiem na `bool`), potem jednostkę
(`unit not in ("C", "F", "K")`), a dopiero na końcu licz.

## Podpowiedź 2

Te same sprawdzenia są potrzebne w `to_celsius` i w `from_celsius`. Zamiast kopiować je dwa razy, napisz
małe funkcje pomocnicze, np. `check_number(value)` i `check_unit(unit)`, które tylko zgłaszają błąd
(niczego nie zwracają). W `to_celsius` granicę zera absolutnego sprawdzaj na **wyniku** w stopniach
Celsjusza, a w `from_celsius` — na argumencie `celsius`.

## Podpowiedź 3

`convert` to jedna linijka: wynik `to_celsius(value, from_unit)` przekaż jako pierwszy argument
do `from_celsius(..., to_unit)`. W `temperature_summary` najpierw `isinstance(readings, list)`
(samo `if not readings` dla `None` zgłosiłoby zły wyjątek), potem pusta lista, a na koniec
`return min(...), max(...), średnia` — trzy wartości po przecinku to jedna krotka.
