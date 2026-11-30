# List, dict i set comprehensions — uzupełnij funkcje oznaczone TODO.
# Wynik każdej funkcji da się zbudować jednym comprehension (plus sprawdzenie danych).


def unique_domains(emails):
    """Zwraca ZBIÓR domen (część po @, małymi literami) z listy adresów.

    unique_domains(["ala@Example.com", "bob@example.com"]) -> {"example.com"}
    ValueError, jeśli adres nie ma dokładnie jednego @; TypeError dla złych typów.
    """
    # TODO
    pass


def letter_positions(text):
    """Zwraca słownik: litera (mała) -> lista indeksów, pod którymi występuje w text.

    letter_positions("banan") -> {"b": [0], "a": [1, 3], "n": [2, 4]}
    Znaki, które nie są literami, pomija. TypeError, jeśli text nie jest napisem.
    """
    # TODO
    pass


def transpose(matrix):
    """Zwraca macierz z zamienionymi wierszami i kolumnami.

    transpose([[1, 2, 3], [4, 5, 6]]) -> [[1, 4], [2, 5], [3, 6]]
    ValueError, jeśli wiersze mają różne długości; TypeError, jeśli matrix nie jest listą list.
    """
    # TODO
    pass
