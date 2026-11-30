## Podpowiedź 1

Każdy walidator ma ten sam szkielet: sprawdź typ (`TypeError`), znormalizuj (`strip()`, `lower()`),
sprawdzaj reguły w kolejności z tabeli i po pierwszej niespełnionej od razu zgłoś `ValueError`,
a na końcu zwróć oczyszczoną wartość. Komunikaty kopiuj z tabeli — nazwę typu da
`type(value).__name__`, a wartość z cudzysłowami — `{name!r}` w f-stringu.

## Podpowiedź 2

W `validate_username` pierwszy znak sprawdzisz przez `name[0] not in string.ascii_lowercase`, a resztę
pętlą po znakach z warunkiem `char not in USERNAME_CHARS`. W `validate_email` przyda się
`email.count("@")` i `email.partition("@")`, które zwraca krotkę `(przed, "@", po)`. W `validate_age`
napis zamień przez `int(value)` w `try`, a `ValueError` z `int()` zamień na własny komunikat przez
`raise ... from error`; dla typów innych niż `str` i `int` (pamiętaj o `bool`) zgłoś `TypeError`.

## Podpowiedź 3

W `validate_registration` utwórz słownik `pole → walidator` w kolejności username, email, age i przejdź
po nim pętlą. Brak pola sprawdź przez `field not in data` **przed** wywołaniem walidatora, a wywołanie
umieść w `try` z `except (TypeError, ValueError) as error:` i dopisaniem `str(error)` do listy błędów.
Potem druga pętla po kluczach `data` — wyłapie nieznane pola. Na koniec, jeśli lista nie jest pusta,
`raise ValidationError("; ".join(errors))`.
