# Rozwiązanie wzorcowe — walidacja formularza rejestracji.

import string

USERNAME_CHARS = string.ascii_lowercase + string.digits + "_"  # 'abc...xyz0123456789_'
MIN_AGE, MAX_AGE = 13, 120


class ValidationError(ValueError):
    """Formularz zawiera błędy; komunikat wymienia wszystkie, rozdzielone "; "."""


def validate_username(value: str) -> str:
    """Zwraca nazwę użytkownika bez spacji na brzegach i małymi literami."""
    if not isinstance(value, str):
        raise TypeError(f"username: oczekiwano napisu, otrzymano {type(value).__name__}")
    name = value.strip().lower()  # najpierw normalizacja, potem reguły
    if not 3 <= len(name) <= 20:
        raise ValueError(f"username: długość musi wynosić od 3 do 20 znaków, otrzymano {len(name)}")
    if name[0] not in string.ascii_lowercase:  # bezpieczne: wiemy już, że name ma co najmniej 3 znaki
        raise ValueError(f"username: musi zaczynać się od litery a-z, otrzymano {name!r}")
    for char in name:
        if char not in USERNAME_CHARS:
            raise ValueError(f"username: dozwolone są tylko litery a-z, cyfry i _, otrzymano {name!r}")
    return name


def validate_email(value: str) -> str:
    """Zwraca adres e-mail bez spacji na brzegach i małymi literami (uproszczona walidacja)."""
    if not isinstance(value, str):
        raise TypeError(f"email: oczekiwano napisu, otrzymano {type(value).__name__}")
    email = value.strip().lower()
    local, _, domain = email.partition("@")  # podział przy pierwszym @
    if email.count("@") != 1 or not local or not domain:
        raise ValueError(f"email: oczekiwano adresu w postaci nazwa@domena, otrzymano {email!r}")
    if "." not in domain or domain.startswith(".") or domain.endswith("."):
        raise ValueError(f"email: domena musi zawierać kropkę, ale nie na brzegu, otrzymano {email!r}")
    return email


def validate_age(value: int | str) -> int:
    """Zwraca wiek jako int; przyjmuje int albo napis z liczbą całkowitą (jak z formularza)."""
    if isinstance(value, str):
        try:
            age = int(value)  # int() sam pomija spacje na brzegach
        except ValueError as error:
            raise ValueError(f"age: oczekiwano liczby całkowitej, otrzymano {value!r}") from error
    elif isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"age: oczekiwano liczby całkowitej, otrzymano {type(value).__name__}")
    else:
        age = value
    if not MIN_AGE <= age <= MAX_AGE:
        raise ValueError(f"age: musi być w zakresie od {MIN_AGE} do {MAX_AGE}, otrzymano {age}")
    return age


# Formularz opisany danymi: pole -> walidator. Kolejność pól = kolejność komunikatów.
FIELDS = {
    "username": validate_username,
    "email": validate_email,
    "age": validate_age,
}


def validate_registration(data: dict) -> dict:
    """Sprawdza cały formularz; zwraca oczyszczone dane albo zgłasza ValidationError ze wszystkimi błędami."""
    if not isinstance(data, dict):
        raise TypeError(f"data: oczekiwano słownika, otrzymano {type(data).__name__}")
    errors = []
    cleaned = {}
    for field, validator in FIELDS.items():
        if field not in data:  # brak pola sprawdzamy przed walidatorem, a nie przez except KeyError
            errors.append(f"{field}: pole jest wymagane")
            continue
        try:
            cleaned[field] = validator(data[field])
        except (TypeError, ValueError) as error:
            # Na granicy formularza każdy zły typ czy wartość to po prostu błąd do pokazania.
            errors.append(str(error))
    for field in data:
        if field not in FIELDS:  # nadmiarowe pola odrzucamy, np. podrzucone "admin": True
            errors.append(f"{field}: nieznane pole")
    if errors:
        raise ValidationError("; ".join(errors))
    return cleaned
