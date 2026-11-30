## Podpowiedź 1

Ograniczenia zapisz przez `Field(...)`: `min_length`, `max_length` i `pattern` dla napisów, `ge` i `le`
dla liczb. Pole opcjonalne potrzebuje wartości domyślnej — sama adnotacja `int | None` bez `= ...`
oznacza pole wymagane. Dla `age` wartość domyślną podasz w środku: `Field(default=None, ge=13, le=120)`.

## Podpowiedź 2

Walidator to metoda z dwoma dekoratorami — najpierw `@field_validator("email")`, pod nim `@classmethod`.
Dostaje wartość pola, a to, co zwróci, trafi do modelu. Zgłoś w nim `ValueError`, gdy w adresie
nie ma `@`, i nie zapomnij o `return` na końcu.

## Podpowiedź 3

W `POST /users` przyjmij parametr `user: UserIn`, zbuduj słownik
`{"id": len(users) + 1, **user.model_dump()}`, dopisz go do `users` i zwróć. Hasło wytnie
`response_model=UserOut` w dekoratorze; dla listy użyj `response_model=list[UserOut]`.
