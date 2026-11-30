# Słowniki — uzupełnij funkcje oznaczone TODO.


def count_words(text):
    """Zwraca słownik: słowo -> liczba wystąpień (małe litery, bez .,!?;: na brzegach).

    count_words("To TO to") -> {"to": 3}
    TypeError, jeśli text nie jest napisem.
    """
    # TODO: przyda się split(), lower(), strip(".,!?;:") i get(słowo, 0)
    pass


def invert(mapping):
    """Zwraca NOWY słownik z zamienionymi kluczami i wartościami.

    invert({"pl": "Polska"}) -> {"Polska": "pl"}
    ValueError, jeśli jakaś wartość się powtarza; TypeError, jeśli mapping nie jest słownikiem.
    """
    # TODO
    pass


def update_stock(stock, changes):
    """Zwraca NOWY stan magazynu po zmianach (dodatnie = dostawa, ujemne = sprzedaż).

    update_stock({"jabłka": 5, "gruszki": 2}, {"jabłka": -5}) -> {"gruszki": 2}
    ValueError, gdy stan spadłby poniżej zera; TypeError, gdy argument nie jest słownikiem.
    """
    # TODO
    pass
