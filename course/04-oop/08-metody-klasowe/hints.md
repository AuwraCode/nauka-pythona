## Podpowiedź 1

W `__init__` sprawdź każdą składową tak samo — pętlą albo funkcją pomocniczą: najpierw
`isinstance(value, bool) or not isinstance(value, int)` → `TypeError`, potem zakres `0 <= value <= 255`
→ `ValueError`. W `to_hex` sklej trzy składowe w jednym f-stringu z formatem `:02x` dla każdej.

## Podpowiedź 2

`is_valid_hex` nie ma ani `self`, ani `cls` — dostaje tylko `text`. Sprawdzaj po kolei: czy to napis,
czy ma długość 7, czy zaczyna się od `#` i czy każdy z pozostałych sześciu znaków jest w `string.hexdigits`.
Na pierwszym niespełnionym warunku zwróć `False`. Nie sprawdzaj formatu przez `int(..., 16)` —
przepuściłoby np. `"#0x1234"`.

## Podpowiedź 3

W `from_hex` najpierw `TypeError` dla nie-napisu, potem `if not cls.is_valid_hex(text): raise ValueError(...)`.
Składowe to `int(text[1:3], 16)`, `int(text[3:5], 16)` i `int(text[5:7], 16)`. Nowy obiekt twórz przez
`cls(...)`, a nie `Color(...)` — tak samo w `gray`, gdzie wszystkie trzy składowe to `level`.
