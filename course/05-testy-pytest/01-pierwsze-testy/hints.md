## Podpowiedź 1

Przejdź po regułach `is_leap_year` i dla każdej napisz osobny test: rok zwykły, rok podzielny
przez 4, pełne stulecie i rok podzielny przez 400. Bierz lata, dla których znasz odpowiedź
na pewno — wszystkie są w treści zadania.

## Podpowiedź 2

Testuj `days_in_month` tak, jakby w ogóle nie korzystała z `is_leap_year` — mogłaby liczyć
przestępność po swojemu (i źle). Sprawdź więc luty nie tylko w zwykłym roku przestępnym, ale też
w „podchwytliwym” stuleciu. Miesiące 30- i 31-dniowe bierz z różnych części roku: reguła
„co drugi miesiąc ma 31 dni” działa tylko do lipca.

## Podpowiedź 3

Każdy test to nazwa w formie zdania i jedna asercja, np.:

```python
def test_century_year_is_not_leap():
    assert is_leap_year(1900) is False


def test_february_has_29_days_in_leap_year():
    assert days_in_month(2024, 2) == 29
```

Dopisz analogiczne testy dla pozostałych reguł — także dla lutego w roku 1900 i dla miesięcy
z drugiej połowy roku.
