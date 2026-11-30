## Podpowiedź 1

Podziel testy na dwie grupy. Pierwsza sprawdza poprawne wyniki — w tym największe poprawne
wartości i spacje na brzegach. Druga sprawdza błędy: po jednym teście (albo jednej tabeli
`parametrize`) na każdy wiersz z tabeli błędów w zadaniu.

## Podpowiedź 2

Przy zakresach liczy się granica: sprawdź pierwszą wartość, która jest już za duża — zarówno
dla godzin, jak i dla minut. Do każdego `pytest.raises` dodaj `match=` z fragmentem komunikatu:
zepsuta funkcja może zgłosić `ValueError` z zupełnie innego powodu niż ten, który testujesz.
Dla `None` sprawdź, że leci dokładnie `TypeError`.

## Podpowiedź 3

Testy błędów formatu mogą wyglądać tak — dopisz podobne dla godzin, minut i złego typu:

```python
@pytest.mark.parametrize("text", ["12-30", "12:3"])
def test_rejects_bad_format(text):
    with pytest.raises(ValueError, match="format"):
        parse_time(text)
```

Pomyśl też o innych napisach w złym formacie: litery zamiast cyfr, pusty napis, sekundy,
znak minus.
