## Podpowiedź 1

Zrób z reguł zadania tabelkę: dla każdej reguły wymyśl tytuł, który ją sprawdza, i wpisz,
jaki slug powinien z niego powstać. Każdy wiersz tej tabelki to jedna krotka `(text, expected)`
w `@pytest.mark.parametrize`.

## Podpowiedź 2

Szukaj tekstów, na których łatwo o pomyłkę: polskie litery (zwłaszcza `ł` — zachowuje się
inaczej niż reszta), kilka spacji albo znaków interpunkcyjnych pod rząd, spacje i wykrzyknik
na brzegach, cyfry. Parametr `separator` sprawdź osobnym testem z trzema parametrami.

## Podpowiedź 3

Szkielet wygląda tak — dopisz kolejne wiersze:

```python
@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Ala ma kota", "ala-ma-kota"),
        ("Python 3", "python-3"),
    ],
)
def test_slugify(text, expected):
    assert slugify(text) == expected
```

Drugi test dostaje `("text", "separator", "expected")` i wywołuje `slugify(text, separator)`.
