# Mini-projekt: walidator PESEL — uzupełnij funkcje oznaczone TODO.
# Możesz dopisać własne funkcje pomocnicze.

WEIGHTS = [1, 3, 7, 9, 1, 3, 7, 9, 1, 3]  # wagi do cyfry kontrolnej


def is_valid_pesel(pesel):
    """Zwraca True, jeśli pesel to poprawny numer PESEL (format, cyfra kontrolna, data).

    TypeError, jeśli pesel nie jest napisem.
    """
    # TODO
    pass


def pesel_gender(pesel):
    """Zwraca "F" albo "M". ValueError dla niepoprawnego numeru."""
    # TODO
    pass


def pesel_birth_date(pesel):
    """Zwraca datę urodzenia "RRRR-MM-DD". ValueError dla niepoprawnego numeru."""
    # TODO
    pass
