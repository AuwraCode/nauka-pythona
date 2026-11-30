# Ukryte słowo

Słowo jest ukryte w tekście, jeśli da się je odczytać, skreślając z tekstu część znaków —
bez przestawiania tych, które zostają. Litery słowa muszą więc występować w tekście w tej
samej kolejności, choć niekoniecznie obok siebie. Na przykład słowo `kot` kryje się
w napisie **ko**lorowy **t**ort.

Napisz funkcję `is_subsequence(word, text)`, która zwraca `True`, jeśli słowo `word` jest
ukryte w tekście `text`, a w przeciwnym razie `False`. Każdy znak tekstu można wykorzystać
tylko raz, więc słowo z dwiema literami `a` potrzebuje w tekście dwóch `a`. Puste słowo
jest ukryte w każdym tekście, także w pustym. Wielkość liter ma znaczenie: `K` i `k`
to różne znaki.

## Przykłady

```python
is_subsequence("kot", "kolorowy tort")   # → True
is_subsequence("tok", "kolorowy tort")   # → False (k stoi przed t)
is_subsequence("aaa", "kawa")            # → False (są tylko dwa a)
is_subsequence("Kot", "kolorowy tort")   # → False (K to nie k)
is_subsequence("", "kawa")               # → True
```

## Ograniczenia

- `0 ≤ len(word) ≤ 100`, `0 ≤ len(text) ≤ 100 000`.
- `word` składa się z liter, a `text` — z liter i spacji.
- Rozwiązanie ma przejść po `text` jeden raz: O(n), gdzie n to długość `text`.
