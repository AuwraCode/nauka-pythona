# Zgodność wzorca

Wzorzec opisuje kształt zdania: każda litera oznacza jakieś słowo. `"abab"` to cztery słowa,
z których pierwsze i trzecie są takie same, drugie i czwarte też, a pierwsze różni się
od drugiego. Pasuje do niego `"tik tak tik tak"`, ale już nie `"tik tik tik tik"`.

Napisz funkcję `matches_pattern(pattern, text)`, która zwraca `True`, jeśli słowa z `text`
pasują do wzorca `pattern`, a w przeciwnym razie `False`. Pasują, gdy spełnione są trzy
warunki: słów jest tyle, ile liter we wzorcu; ta sama litera zawsze oznacza to samo słowo;
różne litery oznaczają różne słowa.

## Przykłady

```python
matches_pattern("abab", "tik tak tik tak")  # → True
matches_pattern("abc", "bim bam bom")       # → True
matches_pattern("abab", "tik tak tak tik")  # → False
matches_pattern("ab", "bum bum")            # → False (a i b = bum)
matches_pattern("aa", "bum bum bum")        # → False (za dużo słów)
```

## Ograniczenia

- `1 ≤ len(pattern) ≤ 100`; wzorzec składa się z małych liter od `a` do `z`.
- `text` to od 1 do 100 słów z małych liter, rozdzielonych pojedynczymi spacjami.
- Rozwiązanie ma działać w czasie O(n), gdzie n to długość `text`.
