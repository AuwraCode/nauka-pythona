# Walidacja danych — uzupełnij funkcje oznaczone TODO.
# Dokładne treści komunikatów są w tabeli w treści zadania.

import string

USERNAME_CHARS = string.ascii_lowercase + string.digits + "_"  # 'abc...xyz0123456789_'


class ValidationError(ValueError):
    """Formularz zawiera błędy; komunikat wymienia wszystkie, rozdzielone "; "."""


def validate_username(value: str) -> str:
    """Zwraca nazwę użytkownika bez spacji na brzegach i małymi literami.

    validate_username("  Ala_Kot ") -> "ala_kot"
    TypeError dla nie-napisu; ValueError dla złej długości, złego pierwszego znaku i niedozwolonych znaków.
    """
    # TODO
    pass


def validate_email(value: str) -> str:
    """Zwraca adres e-mail bez spacji na brzegach i małymi literami.

    validate_email(" Ala@Example.COM") -> "ala@example.com"
    TypeError dla nie-napisu; ValueError dla złego formatu albo złej domeny.
    """
    # TODO
    pass


def validate_age(value: int | str) -> int:
    """Zwraca wiek jako int; przyjmuje int albo napis z liczbą całkowitą.

    validate_age("42") -> 42
    TypeError dla innych typów (także bool i float); ValueError dla napisu, który nie jest
    liczbą całkowitą, i dla wieku spoza zakresu 13–120.
    """
    # TODO
    pass


def validate_registration(data: dict) -> dict:
    """Sprawdza cały formularz i zwraca oczyszczone dane.

    Wszystkie błędy zbiera i zgłasza naraz jako jeden ValidationError.
    TypeError, gdy data nie jest słownikiem.
    """
    # TODO: przyda się słownik pole -> walidator
    pass
