# Rozwiązanie wzorcowe — list, dict i set comprehensions.


def unique_domains(emails):
    """Zwraca zbiór domen (małymi literami) z listy adresów e-mail."""
    if not isinstance(emails, list):
        raise TypeError(f"emails musi być listą, a jest typu {type(emails).__name__}")
    if not all(isinstance(email, str) for email in emails):
        raise TypeError("każdy adres musi być napisem")
    if any(email.count("@") != 1 for email in emails):
        raise ValueError("każdy adres musi zawierać dokładnie jeden znak @")
    # set comprehension: powtórzone domeny same się „zlewają” w jedną
    return {email.split("@")[1].lower() for email in emails}


def letter_positions(text):
    """Zwraca słownik: litera (mała) -> lista indeksów, pod którymi występuje w text."""
    if not isinstance(text, str):
        raise TypeError(f"text musi być napisem, a jest typu {type(text).__name__}")
    lowered = text.lower()  # "A" i "a" to ta sama litera; indeksy się nie zmieniają
    # Zewnętrzny dict comprehension wybiera litery, wewnętrzny list comprehension zbiera ich indeksy.
    # Powtórzona litera wylicza tę samą listę jeszcze raz — wynik się nie zmienia.
    return {
        letter: [index for index, char in enumerate(lowered) if char == letter]
        for letter in lowered
        if letter.isalpha()
    }


def transpose(matrix):
    """Zwraca macierz z zamienionymi wierszami i kolumnami."""
    if not isinstance(matrix, list) or not all(isinstance(row, list) for row in matrix):
        raise TypeError("matrix musi być listą list")
    if not matrix:
        return []
    width = len(matrix[0])
    if any(len(row) != width for row in matrix):
        raise ValueError("wszystkie wiersze muszą mieć tę samą długość")
    # Kolumna i to i-ty element każdego wiersza; dla wierszy pustych (width == 0) wynik to [].
    return [[row[i] for row in matrix] for i in range(width)]
